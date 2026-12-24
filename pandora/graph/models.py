from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class EntityType(str, Enum):
    HOST = "host"
    PORT = "port"
    SERVICE = "service"
    USER = "user"
    GROUP = "group"
    DOMAIN = "domain"
    CREDENTIAL = "credential"
    SESSION = "session"
    SHARE = "share"
    BUCKET = "bucket"
    ROLE = "role"
    POLICY = "policy"
    LAMBDA = "lambda"
    KEY = "key"
    CERTIFICATE = "certificate"
    VULNERABILITY = "vulnerability"
    FINDING = "finding"
    UNKNOWN = "unknown"


class EdgeType(str, Enum):
    # Network
    HAS_PORT = "has_port"
    RUNS_SERVICE = "runs_service"
    CONNECTS_TO = "connects_to"

    # Identity
    MEMBER_OF = "member_of"
    HAS_SESSION = "has_session"
    HAS_CREDENTIAL = "has_credential"
    CAN_AUTHENTICATE = "can_authenticate"
    DELEGATES_TO = "delegates_to"

    # Access
    CAN_READ = "can_read"
    CAN_WRITE = "can_write"
    CAN_EXECUTE = "can_execute"
    CAN_ADMIN = "can_admin"

    # Cloud
    ASSUMES_ROLE = "assumes_role"
    ATTACHED_POLICY = "attached_policy"
    OWNS_BUCKET = "owns_bucket"
    INVOKES_LAMBDA = "invokes_lambda"
    HAS_ACCESS_KEY = "has_access_key"

    # Vulnerability
    HAS_VULN = "has_vuln"
    EXPLOITS = "exploits"
    MITIGATES = "mitigates"

    # Inference
    REACHES = "reaches"
    LEADS_TO = "leads_to"
    DEPENDS_ON = "depends_on"


@dataclass
class GraphNode:
    id: str
    entity_type: EntityType
    label: str
    properties: dict[str, Any] = field(default_factory=dict)
    source_agent: str = ""
    source_skill: str = ""
    first_seen: str = ""
    last_seen: str = ""


@dataclass
class GraphEdge:
    source_id: str
    target_id: str
    edge_type: EdgeType
    label: str = ""
    properties: dict[str, Any] = field(default_factory=dict)
    source_agent: str = ""
    source_skill: str = ""
    confidence: float = 1.0


@dataclass
class AttackPath:
    id: str
    name: str
    description: str
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    entry_point: str
    target: str
    score: float = 0.0
    severity: str = "info"
    exploitability: float = 0.0
    depth: int = 0
    tags: list[str] = field(default_factory=list)
    mitigations: list[str] = field(default_factory=list)


@dataclass
class Graph:
    nodes: dict[str, GraphNode] = field(default_factory=dict)
    edges: list[GraphEdge] = field(default_factory=list)

    def add_node(self, node: GraphNode) -> None:
        if node.id not in self.nodes:
            self.nodes[node.id] = node
        else:
            existing = self.nodes[node.id]
            existing.properties.update(node.properties)
            if node.source_agent:
                existing.source_agent = node.source_agent
            if node.source_skill:
                existing.source_skill = node.source_skill

    def add_edge(self, edge: GraphEdge) -> None:
        # Avoid exact duplicates
        for existing in self.edges:
            if (
                existing.source_id == edge.source_id
                and existing.target_id == edge.target_id
                and existing.edge_type == edge.edge_type
            ):
                existing.properties.update(edge.properties)
                return
        self.edges.append(edge)

    def get_node(self, node_id: str) -> GraphNode | None:
        return self.nodes.get(node_id)

    def get_neighbors(self, node_id: str) -> list[GraphEdge]:
        return [
            e for e in self.edges
            if e.source_id == node_id or e.target_id == node_id
        ]

    def get_outgoing(self, node_id: str) -> list[GraphEdge]:
        return [e for e in self.edges if e.source_id == node_id]

    def get_incoming(self, node_id: str) -> list[GraphEdge]:
        return [e for e in self.edges if e.target_id == node_id]

    def node_count(self) -> int:
        return len(self.nodes)

    def edge_count(self) -> int:
        return len(self.edges)

    def nodes_by_type(self, entity_type: EntityType) -> list[GraphNode]:
        return [n for n in self.nodes.values() if n.entity_type == entity_type]

    def to_dict(self) -> dict:
        return {
            "nodes": [
                {
                    "id": n.id,
                    "type": n.entity_type.value,
                    "label": n.label,
                    "properties": n.properties,
                    "source_agent": n.source_agent,
                    "source_skill": n.source_skill,
                }
                for n in self.nodes.values()
            ],
            "edges": [
                {
                    "source": e.source_id,
                    "target": e.target_id,
                    "type": e.edge_type.value,
                    "label": e.label,
                    "properties": e.properties,
                    "confidence": e.confidence,
                }
                for e in self.edges
            ],
        }
