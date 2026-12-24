from __future__ import annotations

import re
from typing import Any

from .extractor import EntityExtractor
from .models import EdgeType, EntityType, Graph, GraphEdge, GraphNode

_TITLE_SOURCE_RE = re.compile(r"^\[(?P<agent>[^:\]]+):(?P<skill>[^\]]+)\]")


class GraphBuilder:
    """Builds the attack graph from skill findings and state."""

    def __init__(self):
        self.extractor = EntityExtractor()
        self.graph = Graph()

    def build_from_state(self, state) -> Graph:
        self.graph = Graph()
        self.extractor.clear_cache()

        for finding in state.findings:
            evidence = finding.evidence if isinstance(finding.evidence, dict) else {}
            agent, skill = self._parse_source(finding.title)

            entities = self.extractor.extract_from_finding(
                evidence,
                agent or "unknown",
                skill or "unknown",
            )

            for entity in entities:
                self.graph.add_node(entity)

            # Create edges between related entities from same finding
            self._link_entities(entities, evidence)

        # Add state targets as host nodes
        for target in state.targets:
            node = self.extractor._make_node(
                entity_type=EntityType.HOST,
                label=target,
                properties={"address": target, "source": "scope"},
                agent="orchestrator",
                skill="scope",
            )
            self.graph.add_node(node)

        # Add implicit edges
        self._add_implicit_edges()

        return self.graph

    def _parse_source(self, title: str) -> tuple[str, str]:
        # Finding.title is formatted by Agent.run_skill as "[agent:skill] ...";
        # finding.evidence never carries "_agent"/"_skill" keys, so parsing
        # the title is the only place the real source names are available.
        match = _TITLE_SOURCE_RE.match(title or "")
        if not match:
            return "unknown", "unknown"
        return match.group("agent"), match.group("skill")

    def _link_entities(
        self,
        entities: list[GraphNode],
        evidence: dict[str, Any],
    ) -> None:
        if len(entities) < 2:
            return

        ftype = evidence.get("type", "")

        # Host → Port linkage
        hosts = [e for e in entities if e.entity_type.value == "host"]
        ports = [e for e in entities if e.entity_type.value == "port"]
        services = [e for e in entities if e.entity_type.value == "service"]

        for host in hosts:
            for port in ports:
                self.graph.add_edge(GraphEdge(
                    source_id=host.id,
                    target_id=port.id,
                    edge_type=EdgeType.HAS_PORT,
                    label=f"{host.label} has port {port.label}",
                    properties={"finding_type": ftype},
                ))

            for svc in services:
                self.graph.add_edge(GraphEdge(
                    source_id=host.id,
                    target_id=svc.id,
                    edge_type=EdgeType.RUNS_SERVICE,
                    label=f"{host.label} runs {svc.label}",
                    properties={"finding_type": ftype},
                ))

        # Port → Service linkage
        for port in ports:
            for svc in services:
                port_props = port.properties
                svc_props = svc.properties
                if (
                    port_props.get("host") == svc_props.get("host")
                    and port_props.get("port") == svc_props.get("port")
                ):
                    self.graph.add_edge(GraphEdge(
                        source_id=port.id,
                        target_id=svc.id,
                        edge_type=EdgeType.RUNS_SERVICE,
                        label=f"Port {port.label} serves {svc.label}",
                    ))

        # Domain → Host linkage (from DNS)
        domains = [e for e in entities if e.entity_type.value == "domain"]
        for domain in domains:
            for host in hosts:
                self.graph.add_edge(GraphEdge(
                    source_id=domain.id,
                    target_id=host.id,
                    edge_type=EdgeType.CONNECTS_TO,
                    label=f"{domain.label} resolves to {host.label}",
                    properties={"finding_type": ftype},
                ))

    def _add_implicit_edges(self) -> None:
        """Add derived edges based on node properties and relationships."""
        # Find SMB/LDAP services and link them to their hosts
        services = self.graph.nodes_by_type(EntityType.SERVICE)
        hosts = self.graph.nodes_by_type(EntityType.HOST)

        host_map = {h.properties.get("address", ""): h for h in hosts}

        for svc in services:
            svc_host = svc.properties.get("host", "")
            if svc_host and svc_host in host_map:
                host_node = host_map[svc_host]
                # Check if edge already exists
                existing = self.graph.get_outgoing(host_node.id)
                if not any(e.target_id == svc.id for e in existing):
                    self.graph.add_edge(GraphEdge(
                        source_id=host_node.id,
                        target_id=svc.id,
                        edge_type=EdgeType.RUNS_SERVICE,
                        label=f"Host runs {svc.properties.get('name', 'service')}",
                    ))