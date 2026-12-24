import unittest

from pandora.graph.builder import GraphBuilder
from pandora.graph.extractor import EntityExtractor
from pandora.graph.models import EdgeType, EntityType, Graph, GraphEdge, GraphNode
from pandora.graph.pathfinder import PathFinder
from pandora.graph.scorer import PathScorer
from pandora.state import Finding, PandoraState


class GraphModelTests(unittest.TestCase):
    def test_node_creation(self):
        node = GraphNode(
            id="test1",
            entity_type=EntityType.HOST,
            label="192.168.1.1",
            properties={"address": "192.168.1.1"},
        )
        self.assertEqual(node.entity_type, EntityType.HOST)
        self.assertEqual(node.label, "192.168.1.1")

    def test_graph_add_node_dedup(self):
        graph = Graph()
        n1 = GraphNode("a", EntityType.HOST, "host-a", {"ip": "10.0.0.1"})
        n2 = GraphNode("a", EntityType.HOST, "host-a", {"os": "linux"})
        graph.add_node(n1)
        graph.add_node(n2)
        self.assertEqual(graph.node_count(), 1)
        self.assertEqual(graph.nodes["a"].properties["os"], "linux")
        self.assertEqual(graph.nodes["a"].properties["ip"], "10.0.0.1")

    def test_graph_add_edge_dedup(self):
        graph = Graph()
        n1 = GraphNode("a", EntityType.HOST, "host-a")
        n2 = GraphNode("b", EntityType.PORT, "host-a:80")
        graph.add_node(n1)
        graph.add_node(n2)

        e1 = GraphEdge("a", "b", EdgeType.HAS_PORT)
        e2 = GraphEdge("a", "b", EdgeType.HAS_PORT)
        graph.add_edge(e1)
        graph.add_edge(e2)
        self.assertEqual(graph.edge_count(), 1)


class EntityExtractorTests(unittest.TestCase):
    def test_extract_port_finding(self):
        extractor = EntityExtractor()
        finding = {
            "type": "open_port",
            "host": "10.0.0.1",
            "port": 80,
            "protocol": "tcp",
            "service": "http",
            "product": "nginx",
            "version": "1.18",
        }
        entities = extractor.extract_from_finding(finding, "recon", "port_scan")
        self.assertEqual(len(entities), 3)  # host, port, service

        types = {e.entity_type for e in entities}
        self.assertIn(EntityType.HOST, types)
        self.assertIn(EntityType.PORT, types)
        self.assertIn(EntityType.SERVICE, types)

    def test_extract_dns_finding(self):
        extractor = EntityExtractor()
        finding = {
            "type": "dns_record",
            "record_type": "A",
            "domain": "example.com",
            "records": ["93.184.216.34"],
        }
        entities = extractor.extract_from_finding(finding, "recon", "dns_enum")
        types = {e.entity_type for e in entities}
        self.assertIn(EntityType.DOMAIN, types)
        self.assertIn(EntityType.HOST, types)


class GraphBuilderTests(unittest.TestCase):
    def test_build_from_state(self):
        state = PandoraState(engagement="test")
        state.add_finding(Finding(
            title="Open port",
            severity="info",
            target="10.0.0.1",
            description="Port 80 open",
            evidence={
                "type": "open_port",
                "host": "10.0.0.1",
                "port": 80,
                "protocol": "tcp",
                "service": "http",
            },
        ))

        builder = GraphBuilder()
        graph = builder.build_from_state(state)

        self.assertGreater(graph.node_count(), 0)
        self.assertGreater(graph.edge_count(), 0)

        hosts = graph.nodes_by_type(EntityType.HOST)
        self.assertEqual(len(hosts), 1)
        self.assertEqual(hosts[0].label, "10.0.0.1")


class PathFinderTests(unittest.TestCase):
    def _build_test_graph(self):
        graph = Graph()
        nodes = [
            GraphNode("h1", EntityType.HOST, "external-host"),
            GraphNode("p1", EntityType.PORT, "external-host:443"),
            GraphNode("s1", EntityType.SERVICE, "https on external-host:443"),
            GraphNode("h2", EntityType.HOST, "internal-host"),
            GraphNode("s2", EntityType.SHARE, "\\\\internal-host\\secrets"),
        ]
        for n in nodes:
            graph.add_node(n)

        edges = [
            GraphEdge("h1", "p1", EdgeType.HAS_PORT),
            GraphEdge("h1", "s1", EdgeType.RUNS_SERVICE),
            GraphEdge("p1", "s1", EdgeType.RUNS_SERVICE),
            GraphEdge("s1", "h2", EdgeType.CONNECTS_TO),
            GraphEdge("h2", "s2", EdgeType.CAN_READ),
        ]
        for e in edges:
            graph.add_edge(e)

        return graph

    def test_find_paths(self):
        graph = self._build_test_graph()
        finder = PathFinder(graph, max_depth=5)
        paths = finder.find_all_paths()

        self.assertGreater(len(paths), 0)

        # Should find path from external host to share
        share_paths = [
            p for p in paths
            if any(n.entity_type == EntityType.SHARE for n in p.nodes)
        ]
        self.assertGreater(len(share_paths), 0)

    def test_chokepoints(self):
        graph = self._build_test_graph()
        finder = PathFinder(graph, max_depth=5)
        chokepoints = finder.find_chokepoints()
        # In this small graph, no node appears in enough paths to be a chokepoint
        self.assertIsInstance(chokepoints, list)


class PathScorerTests(unittest.TestCase):
    def test_score_path(self):
        graph = Graph()
        n1 = GraphNode("h1", EntityType.HOST, "entry-host")
        n2 = GraphNode("c1", EntityType.CREDENTIAL, "admin-creds", {"severity": "critical"})
        graph.add_node(n1)
        graph.add_node(n2)
        graph.add_edge(GraphEdge("h1", "c1", EdgeType.HAS_CREDENTIAL))

        from pandora.graph.models import AttackPath
        path = AttackPath(
            id="test",
            name="test path",
            description="test",
            nodes=[n1, n2],
            edges=graph.edges,
            entry_point="h1",
            target="c1",
            depth=1,
        )

        scorer = PathScorer()
        scored = scorer.score_path(path)

        self.assertGreater(scored.score, 0)
        self.assertIn(scored.severity, ["low", "medium", "high", "critical"])
        self.assertTrue(len(scored.tags) > 0)
        self.assertTrue(len(scored.mitigations) > 0)


if __name__ == "__main__":
    unittest.main()
