from collections import deque
from typing import Dict, List, Optional
import networkx as nx

from .storage import GraphStorage


class GraphQueryEngine:
    def __init__(self, storage: GraphStorage) -> None:
        self.storage = storage

    def get_node(self, node_id: str) -> Optional[Dict]:
        return self.storage.get_node(node_id)

    def get_nodes(self, node_type: Optional[str] = None, filters: Optional[Dict] = None) -> List[Dict]:
        return self.storage.get_nodes(node_type=node_type, filters=filters)

    def get_owner(self, node_id: str) -> Optional[str]:
        for _, target, _, attrs in self.storage.graph.out_edges(node_id, keys=True, data=True):
            if attrs.get("type") == "owned_by":
                return target
        return None

    def downstream(self, node_id: str, edge_types: Optional[List[str]] = None) -> List[str]:
        return self._traverse(node_id, direction="out", edge_types=edge_types)

    def upstream(self, node_id: str, edge_types: Optional[List[str]] = None) -> List[str]:
        return self._traverse(node_id, direction="in", edge_types=edge_types)

    def blast_radius(self, node_id: str, edge_types: Optional[List[str]] = None) -> Dict[str, List[str]]:
        down = self.downstream(node_id, edge_types=edge_types)
        up = self.upstream(node_id, edge_types=edge_types)
        teams = self._affected_teams(down + up + [node_id])
        return {
            "downstream": down,
            "upstream": up,
            "teams": teams,
        }

    def path(self, source_id: str, target_id: str, edge_types: Optional[List[str]] = None) -> Optional[List[str]]:
        if edge_types:
            subgraph = nx.MultiDiGraph(
                ((u, v, k, d) for u, v, k, d in self.storage.graph.edges(keys=True, data=True) if d.get("type") in edge_types)
            )
        else:
            subgraph = self.storage.graph
        try:
            p = nx.shortest_path(subgraph, source=source_id, target=target_id)
            return p
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def _traverse(self, node_id: str, direction: str, edge_types: Optional[List[str]] = None) -> List[str]:
        visited = set([node_id])
        queue = deque([node_id])
        results: List[str] = []
        while queue:
            current = queue.popleft()
            if direction == "out":
                iterator = self.storage.graph.out_edges(current, keys=True, data=True)
                idx = 1
            else:
                iterator = self.storage.graph.in_edges(current, keys=True, data=True)
                idx = 0
            for edge in iterator:
                target = edge[idx]
                attrs = edge[3]
                if edge_types and attrs.get("type") not in edge_types:
                    continue
                if target in visited:
                    continue
                visited.add(target)
                results.append(target)
                queue.append(target)
        return results

    def _affected_teams(self, node_ids: List[str]) -> List[str]:
        teams = set()
        for node_id in node_ids:
            node = self.storage.get_node(node_id)
            if not node:
                continue
            team = node.get("team")
            if team:
                teams.add(f"team:{team}")
            owner = self.get_owner(node_id)
            if owner:
                teams.add(owner)
        return sorted(teams)
