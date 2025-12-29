import os
from typing import List, Tuple
import yaml

from graph.models import Node, Edge
from .base import Connector


class TeamsConnector(Connector):
    def __init__(self, file_path: str = "./data/teams.yaml") -> None:
        self.file_path = file_path

    def load(self) -> Tuple[List[Node], List[Edge]]:
        if not os.path.exists(self.file_path):
            return [], []
        with open(self.file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        teams = data.get("teams", [])
        nodes: List[Node] = []
        edges: List[Edge] = []
        for team in teams:
            name = team.get("name")
            node_id = f"team:{name}"
            nodes.append(
                Node(
                    id=node_id,
                    type="team",
                    name=name,
                    properties={
                        "lead": team.get("lead"),
                        "slack_channel": team.get("slack_channel"),
                        "pagerduty_schedule": team.get("pagerduty_schedule"),
                    },
                )
            )
            for owned in team.get("owns", []) or []:
                # we do not know type yet; default to service and will be resolved by queries
                edges.append(
                    Edge(
                        id=f"edge:{name}-owns-{owned}",
                        type="owns",
                        source=node_id,
                        target=f"service:{owned}",
                        properties={},
                    )
                )
                edges.append(
                    Edge(
                        id=f"edge:{owned}-owned_by-{name}",
                        type="owned_by",
                        source=f"service:{owned}",
                        target=node_id,
                        properties={},
                    )
                )
        return nodes, edges
