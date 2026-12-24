from ..graph.builder import GraphBuilder
from ..graph.exporter import GraphExporter
from ..graph.pathfinder import PathFinder
from ..graph.scorer import PathScorer
from ..state import Finding
from .base import Agent


class GraphAgent(Agent):
    name = "graph"

    def run(self) -> None:
        self.enforce_policy("run_graph_analysis")
        self.logger.info("[graph] building attack graph from state")

        # Build graph
        builder = GraphBuilder()
        graph = builder.build_from_state(self.state)

        self.logger.info(
            "[graph] graph built: %d nodes, %d edges",
            graph.node_count(),
            graph.edge_count(),
        )

        # Find paths
        finder = PathFinder(graph, max_depth=8)
        raw_paths = finder.find_all_paths()
        self.logger.info("[graph] found %d raw paths", len(raw_paths))

        # Score paths
        scorer = PathScorer()
        scored_paths = scorer.score_all(raw_paths)
        self.logger.info("[graph] scored %d paths", len(scored_paths))

        # Find chokepoints
        chokepoints = finder.find_chokepoints()
        if chokepoints:
            self.logger.info("[graph] found %d chokepoints", len(chokepoints))
            for cp in chokepoints[:5]:
                self.state.add_finding(Finding(
                    title=f"Chokepoint: {cp.label}",
                    severity="medium",
                    target=cp.label,
                    description=f"High-centrality node appearing in multiple attack paths ({cp.entity_type.value})",
                    evidence={
                        "node_id": cp.id,
                        "node_type": cp.entity_type.value,
                        "properties": cp.properties,
                    },
                    remediation="Prioritize hardening this node to disrupt multiple attack paths simultaneously.",
                ))

        # Record top paths as findings
        for path in scored_paths[:10]:
            self.state.add_finding(Finding(
                title=f"Attack Path: {path.name}",
                severity=path.severity,
                target=path.nodes[-1].label if path.nodes else "unknown",
                description=path.description,
                evidence={
                    "path_id": path.id,
                    "score": path.score,
                    "depth": path.depth,
                    "exploitability": path.exploitability,
                    "tags": path.tags,
                    "nodes": [n.label for n in path.nodes],
                    "node_types": [n.entity_type.value for n in path.nodes],
                },
                remediation="; ".join(path.mitigations),
            ))

        # Export
        exporter = GraphExporter()
        exports_dir = self.workspace.exports / "graph"
        exports_dir.mkdir(parents=True, exist_ok=True)

        exporter.export_graph_json(graph, exports_dir / "graph.json")
        exporter.export_graphviz(graph, exports_dir / "graph.dot")
        exporter.export_paths_json(scored_paths, exports_dir / "paths.json")
        exporter.export_paths_markdown(scored_paths, exports_dir / "paths.md")
        exporter.export_paths_graphviz(scored_paths, exports_dir / "paths.dot")

        self.logger.info("[graph] exports written to %s", exports_dir)
        self.state.add_note(
            f"Graph analysis: {graph.node_count()} nodes, "
            f"{graph.edge_count()} edges, "
            f"{len(scored_paths)} attack paths identified"
        )
