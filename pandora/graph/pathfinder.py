from __future__ import annotations

import hashlib
from collections import deque
from typing import Any

from .models import AttackPath, EdgeType, EntityType, Graph, GraphEdge, GraphNode


class PathFinder:
    """Finds attack paths through the graph using BFS with depth limiting."""

    def __init__(self, graph: Graph, max_depth: int = 8):
        self.graph = graph
        self.max_depth = max_depth

    def find_all_paths(
        self,
        entry_types: list[EntityType] | None = None,
        target_types: list[EntityType] | None = None,
    ) -> list[AttackPath]:
        entries = self._get_entry_nodes(entry_types)
        targets = self._get_target_nodes(target_types)
        paths = []

        for entry in entries:
            found = self._bfs_from(entry, targets)
            paths.extend(found)

        # Deduplicate by node sequence
        seen = set()
        unique_paths = []
        for path in paths:
            key = self._path_key(path)
            if key not in seen:
                seen.add(key)
                unique_paths.append(path)

        return unique_paths

    def find_paths_to_node(self, target_node_id: str) -> list[AttackPath]:
        target = self.graph.get_node(target_node_id)
        if not target:
            return []

        entries = self._get_entry_nodes()
        paths = []
        for entry in entries:
            found = self._bfs_from(entry, [target])
            paths.extend(found)
        return paths

    def find_chokepoints(self) -> list[GraphNode]:
        """Identify high-centrality nodes that appear in many paths."""
        path_count: dict[str, int] = {}
        all_paths = self.find_all_paths()

        for path in all_paths:
            for node in path.nodes:
                if node.id not in (path.entry_point, path.target):
                    path_count[node.id] = path_count.get(node.id, 0) + 1

        if not path_count:
            return []

        max_count = max(path_count.values())
        threshold = max(1, int(max_count * 0.5))

        chokepoints = []
        for node_id, count in path_count.items():
            if count >= threshold:
                node = self.graph.get_node(node_id)
                if node:
                    chokepoints.append(node)

        return sorted(chokepoints, key=lambda n: path_count[n.id], reverse=True)

    def _get_entry_nodes(
        self,
        entry_types: list[EntityType] | None = None,
    ) -> list[GraphNode]:
        types = entry_types or [EntityType.HOST, EntityType.DOMAIN, EntityType.USER]
        entries = []
        for t in types:
            entries.extend(self.graph.nodes_by_type(t))
        return entries

    def _get_target_nodes(
        self,
        target_types: list[EntityType] | None = None,
    ) -> list[GraphNode]:
        types = target_types or [
            EntityType.CREDENTIAL,
            EntityType.SESSION,
            EntityType.SHARE,
            EntityType.BUCKET,
            EntityType.ROLE,
            EntityType.SERVICE,
        ]
        targets = []
        for t in types:
            targets.extend(self.graph.nodes_by_type(t))
        return targets

    def _bfs_from(
        self,
        entry: GraphNode,
        targets: list[GraphNode],
    ) -> list[AttackPath]:
        paths = []
        target_ids = {t.id for t in targets if t.id != entry.id}

        if not target_ids:
            return paths

        # BFS with path tracking
        queue = deque([(entry.id, [entry.id], [])])

        while queue:
            current_id, node_path, edge_path = queue.popleft()

            if len(node_path) > self.max_depth:
                continue

            if current_id in target_ids and len(node_path) > 1:
                path = self._build_path(entry.id, current_id, node_path, edge_path)
                if path:
                    paths.append(path)
                continue

            for edge in self.graph.get_outgoing(current_id):
                next_id = edge.target_id
                if next_id not in node_path:  # Avoid cycles
                    next_node = self.graph.get_node(next_id)
                    if next_node:
                        queue.append((
                            next_id,
                            node_path + [next_id],
                            edge_path + [edge],
                        ))

        return paths

    def _build_path(
        self,
        entry_id: str,
        target_id: str,
        node_ids: list[str],
        edges: list[GraphEdge],
    ) -> AttackPath | None:
        nodes = []
        for nid in node_ids:
            node = self.graph.get_node(nid)
            if node:
                nodes.append(node)

        if len(nodes) < 2:
            return None

        path_id = hashlib.sha256(
            "->".join(node_ids).encode()
        ).hexdigest()[:12]

        entry_node = self.graph.get_node(entry_id)
        target_node = self.graph.get_node(target_id)

        # Generate human-readable name
        entry_label = entry_node.label if entry_node else entry_id
        target_label = target_node.label if target_node else target_id
        name = f"{entry_label} → {target_label}"

        # Build description from edge labels
        steps = []
        for edge in edges:
            steps.append(edge.label or f"{edge.edge_type.value}")

        description = "Attack path: " + " | ".join(steps)

        return AttackPath(
            id=path_id,
            name=name,
            description=description,
            nodes=nodes,
            edges=edges,
            entry_point=entry_id,
            target=target_id,
            depth=len(nodes) - 1,
        )

    def _path_key(self, path: AttackPath) -> str:
        return "->".join(n.id for n in path.nodes)
