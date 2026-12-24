from __future__ import annotations

from .models import AttackPath, EdgeType, EntityType


class PathScorer:
    """Scores attack paths based on multiple risk factors."""

    # Severity weights for entity types found in path
    ENTITY_SEVERITY = {
        EntityType.CREDENTIAL: 10.0,
        EntityType.SESSION: 9.0,
        EntityType.SHARE: 7.0,
        EntityType.BUCKET: 7.0,
        EntityType.ROLE: 8.0,
        EntityType.SERVICE: 5.0,
        EntityType.VULNERABILITY: 8.0,
        EntityType.USER: 6.0,
        EntityType.GROUP: 5.0,
        EntityType.KEY: 8.0,
        EntityType.LAMBDA: 6.0,
        EntityType.CERTIFICATE: 4.0,
        EntityType.HOST: 3.0,
        EntityType.PORT: 2.0,
        EntityType.DOMAIN: 2.0,
    }

    # Edge type exploitability weights
    EDGE_WEIGHTS = {
        EdgeType.HAS_CREDENTIAL: 1.0,
        EdgeType.HAS_SESSION: 0.95,
        EdgeType.CAN_ADMIN: 0.9,
        EdgeType.CAN_EXECUTE: 0.85,
        EdgeType.EXPLOITS: 0.9,
        EdgeType.CAN_WRITE: 0.8,
        EdgeType.ASSUMES_ROLE: 0.85,
        EdgeType.DELEGATES_TO: 0.8,
        EdgeType.CAN_READ: 0.6,
        EdgeType.RUNS_SERVICE: 0.5,
        EdgeType.HAS_PORT: 0.3,
        EdgeType.CONNECTS_TO: 0.3,
        EdgeType.MEMBER_OF: 0.4,
        EdgeType.REACHES: 0.5,
        EdgeType.LEADS_TO: 0.5,
    }

    def score_path(self, path: AttackPath) -> AttackPath:
        entity_score = self._score_entities(path)
        edge_score = self._score_edges(path)
        depth_score = self._score_depth(path)
        uniqueness_score = self._score_uniqueness(path)

        # Weighted combination
        raw_score = (
            entity_score * 0.35
            + edge_score * 0.30
            + depth_score * 0.20
            + uniqueness_score * 0.15
        )

        # Normalize to 0-100
        path.score = min(100.0, round(raw_score, 2))
        path.exploitability = min(100.0, round((entity_score + edge_score) / 2, 2))
        path.severity = self._score_to_severity(path.score)

        path.tags = self._generate_tags(path)
        path.mitigations = self._suggest_mitigations(path)

        return path

    def score_all(self, paths: list[AttackPath]) -> list[AttackPath]:
        scored = [self.score_path(p) for p in paths]
        return sorted(scored, key=lambda p: p.score, reverse=True)

    def _score_entities(self, path: AttackPath) -> float:
        total = 0.0
        for node in path.nodes:
            weight = self.ENTITY_SEVERITY.get(node.entity_type, 1.0)
            # Boost for high-value properties
            props = node.properties
            if props.get("severity") == "critical":
                weight *= 1.5
            elif props.get("severity") == "high":
                weight *= 1.3
            if props.get("banner") or props.get("version"):
                weight *= 1.1
            total += weight
        return min(100.0, total * 10)

    def _score_edges(self, path: AttackPath) -> float:
        if not path.edges:
            return 0.0
        total = sum(
            self.EDGE_WEIGHTS.get(e.edge_type, 0.3)
            for e in path.edges
        )
        return min(100.0, (total / len(path.edges)) * 100)

    def _score_depth(self, path: AttackPath) -> float:
        # Shorter paths are generally higher risk (fewer hops = easier)
        if path.depth <= 1:
            return 100.0
        elif path.depth == 2:
            return 85.0
        elif path.depth == 3:
            return 70.0
        elif path.depth == 4:
            return 55.0
        elif path.depth <= 6:
            return 35.0
        else:
            return 20.0

    def _score_uniqueness(self, path: AttackPath) -> float:
        # Paths through rare node types are more interesting
        type_counts: dict[str, int] = {}
        for node in path.nodes:
            t = node.entity_type.value
            type_counts[t] = type_counts.get(t, 0) + 1

        # More diverse node types = higher uniqueness
        diversity = len(type_counts) / max(1, len(path.nodes))
        return diversity * 100.0

    def _score_to_severity(self, score: float) -> str:
        if score >= 80:
            return "critical"
        elif score >= 60:
            return "high"
        elif score >= 40:
            return "medium"
        elif score >= 20:
            return "low"
        else:
            return "info"

    def _generate_tags(self, path: AttackPath) -> list[str]:
        tags = []
        types_in_path = {n.entity_type for n in path.nodes}

        if EntityType.CREDENTIAL in types_in_path:
            tags.append("credential-access")
        if EntityType.SESSION in types_in_path:
            tags.append("session-hijack")
        if EntityType.BUCKET in types_in_path:
            tags.append("cloud-exposure")
        if EntityType.ROLE in types_in_path:
            tags.append("privilege-escalation")
        if EntityType.SERVICE in types_in_path:
            tags.append("service-exploitation")
        if EntityType.DOMAIN in types_in_path:
            tags.append("external-entry")
        if path.depth <= 2:
            tags.append("short-path")
        if path.depth >= 5:
            tags.append("complex-path")

        return tags

    def _suggest_mitigations(self, path: AttackPath) -> list[str]:
        mitigations = []
        types_in_path = {n.entity_type for n in path.nodes}
        edge_types = {e.edge_type for e in path.edges}

        if EntityType.CREDENTIAL in types_in_path:
            mitigations.append("Rotate exposed credentials and enforce MFA")
        if EntityType.SESSION in types_in_path:
            mitigations.append("Implement session timeout and anomaly detection")
        if EntityType.BUCKET in types_in_path:
            mitigations.append("Apply least-privilege bucket policies and enable access logging")
        if EntityType.SERVICE in types_in_path:
            mitigations.append("Patch or upgrade exposed services")
        if EdgeType.HAS_PORT in edge_types:
            mitigations.append("Close unnecessary ports and implement network segmentation")
        if EntityType.DOMAIN in types_in_path:
            mitigations.append("Harden perimeter services and implement WAF")
        if not mitigations:
            mitigations.append("Review and restrict unnecessary access paths")

        return mitigations
