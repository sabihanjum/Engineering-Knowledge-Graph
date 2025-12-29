from scripts.build_graph import build_graph
from graph.query import GraphQueryEngine
from graph.storage import GraphStorage


def test_build_graph(tmp_path):
    store = tmp_path / "graph.json"
    storage = build_graph(store_path=str(store))
    engine = GraphQueryEngine(storage)
    # basic presence checks
    assert engine.get_node("service:order-service")
    assert engine.get_node("database:orders-db") or engine.get_node("service:orders-db")
    assert "team:orders-team" in engine.blast_radius("service:order-service")["teams"]
