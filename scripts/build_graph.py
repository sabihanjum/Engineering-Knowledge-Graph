from typing import List, Tuple

from connectors.docker_compose import DockerComposeConnector
from connectors.teams import TeamsConnector
from connectors.kubernetes import KubernetesConnector
from graph.storage import GraphStorage
from graph.models import Node, Edge


def load_all_connectors() -> List:
    return [
        DockerComposeConnector(),
        TeamsConnector(),
        KubernetesConnector(),
    ]


def build_graph(store_path: str = "./data/graph.json") -> GraphStorage:
    storage = GraphStorage(store_path)
    storage.clear()
    nodes: List[Node] = []
    edges: List[Edge] = []
    for connector in load_all_connectors():
        connector_nodes, connector_edges = connector.load()
        nodes.extend(connector_nodes)
        edges.extend(connector_edges)
    storage.bulk_upsert(nodes, edges)
    storage.save()
    return storage


if __name__ == "__main__":
    build_graph()
