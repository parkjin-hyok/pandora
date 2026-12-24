from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import AttackPath, Graph


class GraphExporter:
    """Exports graph and attack paths to various formats."""

    def export_graph_json(self, graph: Graph, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(graph.to_dict(), indent=2))
        return path

    def export_paths_json(
        self,
        paths: list[AttackPath],
        path: str | Path,
    ) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "total_paths": len(paths),
            "paths": [self._path_to_dict(p) for p in paths],
        }
        path.write_text(json.dumps(data, indent=2))
        return path

    def export_paths_markdown(
        self,
        paths: list[AttackPath],
        path: str | Path,
    ) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        lines = [
            "# Pandora Attack Path Analysis",
            "",
            f"Total paths identified: {len(paths)}",
            "",
        ]

        for i, p in enumerate(paths, 1):
            lines.extend([
                f"## {i}. {p.name}",
                "",
                f"**Score:** {p.score}/100",
                f"**Severity:** {p.severity}",
                f"**Depth:** {p.depth} hops",
                f"**Exploitability:** {p.exploitability}/100",
                "",
                "### Path",
            ])

            for j, node in enumerate(p.nodes):
                prefix = "🎯" if j == 0 else ("🏁" if j == len(p.nodes) - 1 else "→")
                lines.append(f"{prefix} **{node.label}** ({node.entity_type.value})")

            if p.tags:
                lines.extend(["", f"**Tags:** {', '.join(p.tags)}"])

            if p.mitigations:
                lines.extend(["", "### Mitigations"])
                for m in p.mitigations:
                    lines.append(f"- {m}")

            lines.append("")

        path.write_text("\n".join(lines))
        return path

    def export_graphviz(self, graph: Graph, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        lines = ["digraph Pandora {", "  rankdir=LR;", ""]

        # Node styles by type
        type_colors = {
            "host": "#ff9999",
            "domain": "#99ccff",
            "user": "#99ff99",
            "service": "#ffcc99",
            "port": "#cccccc",
            "credential": "#ff6666",
            "session": "#ff66ff",
            "bucket": "#ffff99",
            "role": "#cc99ff",
            "certificate": "#99ffff",
        }

        for node in graph.nodes.values():
            color = type_colors.get(node.entity_type.value, "#ffffff")
            label = node.label.replace('"', '\\"')
            lines.append(
                f'  "{node.id}" [label="{label}\\n({node.entity_type.value})", '
                f'style=filled, fillcolor="{color}"];'
            )

        lines.append("")

        for edge in graph.edges:
            label = edge.label.replace('"', '\\"') if edge.label else edge.edge_type.value
            lines.append(
                f'  "{edge.source_id}" -> "{edge.target_id}" '
                f'[label="{label}"];'
            )

        lines.append("}")
        path.write_text("\n".join(lines))
        return path

    def export_paths_graphviz(
        self,
        paths: list[AttackPath],
        path: str | Path,
    ) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        lines = ["digraph AttackPaths {", "  rankdir=LR;", ""]

        for i, p in enumerate(paths):
            cluster_name = f"cluster_{p.id}"
            lines.append(f"  subgraph {cluster_name} {{")
            lines.append(f'    label="{p.name} (score: {p.score})";')

            for node in p.nodes:
                label = node.label.replace('"', '\\"')
                lines.append(
                    f'    "{node.id}" [label="{label}\\n({node.entity_type.value})"];'
                )

            for edge in p.edges:
                lines.append(f'    "{edge.source_id}" -> "{edge.target_id}";')

            lines.append("  }")
            lines.append("")

        lines.append("}")
        path.write_text("\n".join(lines))
        return path

    def _path_to_dict(self, path: AttackPath) -> dict[str, Any]:
        return {
            "id": path.id,
            "name": path.name,
            "description": path.description,
            "score": path.score,
            "severity": path.severity,
            "exploitability": path.exploitability,
            "depth": path.depth,
            "entry_point": path.entry_point,
            "target": path.target,
            "tags": path.tags,
            "mitigations": path.mitigations,
            "nodes": [
                {
                    "id": n.id,
                    "type": n.entity_type.value,
                    "label": n.label,
                    "properties": n.properties,
                }
                for n in path.nodes
            ],
            "edges": [
                {
                    "source": e.source_id,
                    "target": e.target_id,
                    "type": e.edge_type.value,
                    "label": e.label,
                }
                for e in path.edges
            ],
        }
