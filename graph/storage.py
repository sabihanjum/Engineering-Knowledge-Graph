import json
import os
from typing import Dict, List, Optional, Iterable

import networkx as nx

from .models import Node, Edge


class GraphStorage:
    """Lightweight graph storage using NetworkX with JSON persistence."""

    def __init__(self, store_path: str = "./data/graph.json") -> None:
        self.store_path = store_path
        self.graph = nx.MultiDiGraph()
        if os.path.exists(self.store_path):
            self._load()

    # Node operations
    def upsert_node(self, node: Node) -> None:
        data = {
            "type": node.type,
            "name": node.name,
            **node.properties,
        }
        self.graph.add_node(node.id, **data)

    def get_node(self, node_id: str) -> Optional[Dict]:
        if node_id in self.graph.nodes:
            data = dict(self.graph.nodes[node_id])
            data.update({"id": node_id})
            return data
        return None

    def get_nodes(self, node_type: Optional[str] = None, filters: Optional[Dict] = None) -> List[Dict]:
        filters = filters or {}
        nodes = []
        for node_id, attrs in self.graph.nodes(data=True):
            if node_type and attrs.get("type") != node_type:
                continue
            if any(attrs.get(k) != v for k, v in filters.items()):
                continue
            node = dict(attrs)
            node.update({"id": node_id})
            nodes.append(node)
        return nodes

    def delete_node(self, node_id: str) -> None:
        if node_id in self.graph:
            self.graph.remove_node(node_id)

    # Edge operations
    def upsert_edge(self, edge: Edge) -> None:
        key = edge.id
        # remove any existing parallel edge with same id
        if self.graph.has_edge(edge.source, edge.target, key=key):
            self.graph.remove_edge(edge.source, edge.target, key=key)
        self.graph.add_edge(edge.source, edge.target, key=key, **{
            "id": edge.id,
            "type": edge.type,
            **edge.properties,
        })

    def get_edges(self, edge_type: Optional[str] = None) -> List[Dict]:
        edges = []
        for u, v, key, attrs in self.graph.edges(keys=True, data=True):
            if edge_type and attrs.get("type") != edge_type:
                continue
            edge = dict(attrs)
            edge.update({"source": u, "target": v})
            edges.append(edge)
        return edges

    def delete_edge(self, edge_id: str) -> None:
        for u, v, key, attrs in list(self.graph.edges(keys=True, data=True)):
            if attrs.get("id") == edge_id:
                self.graph.remove_edge(u, v, key=key)

    # Persistence
    def save(self) -> None:
        os.makedirs(os.path.dirname(self.store_path), exist_ok=True)
        data = {
            "nodes": [
                {"id": node_id, **attrs}
                for node_id, attrs in self.graph.nodes(data=True)
            ],
            "edges": [
                {"source": u, "target": v, **attrs}
                for u, v, key, attrs in self.graph.edges(keys=True, data=True)
            ],
        }
        with open(self.store_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _load(self) -> None:
        with open(self.store_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.graph = nx.MultiDiGraph()
        for node in data.get("nodes", []):
            node_id = node.pop("id")
            self.graph.add_node(node_id, **node)
        for edge in data.get("edges", []):
            source = edge.pop("source")
            target = edge.pop("target")
            edge_id = edge.get("id")
            self.graph.add_edge(source, target, key=edge_id, **edge)

    # Bulk helpers
    def bulk_upsert(self, nodes: Iterable[Node], edges: Iterable[Edge]) -> None:
        for node in nodes:
            self.upsert_node(node)
        for edge in edges:
            self.upsert_edge(edge)

    def clear(self) -> None:
        self.graph = nx.MultiDiGraph()

    # Introspection
    def has_node(self, node_id: str) -> bool:
        return node_id in self.graph

    def neighbors(self, node_id: str, direction: str = "out", edge_types: Optional[List[str]] = None) -> List[str]:
        if direction == "out":
            iterator = self.graph.out_edges(node_id, keys=True, data=True)
            idx = 1
        else:
            iterator = self.graph.in_edges(node_id, keys=True, data=True)
            idx = 0
        results = []
        for edge in iterator:
            attrs = edge[3]
            if edge_types and attrs.get("type") not in edge_types:
                continue
            results.append(edge[idx])
        return results
