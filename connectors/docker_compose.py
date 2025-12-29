import os
import re
from typing import Dict, List, Tuple
import yaml

from graph.models import Node, Edge
from .base import Connector


def _extract_service_name_from_url(url: str) -> str:
    # rough parse: strip protocol and port
    without_proto = re.sub(r"^[a-zA-Z]+://", "", url)
    host = without_proto.split(":" if ":" in without_proto else "/")[0]
    return host


class DockerComposeConnector(Connector):
    def __init__(self, file_path: str = "./data/docker-compose.yml") -> None:
        self.file_path = file_path

    def load(self) -> Tuple[List[Node], List[Edge]]:
        if not os.path.exists(self.file_path):
            return [], []
        with open(self.file_path, "r", encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        services = doc.get("services", {})
        nodes: List[Node] = []
        edges: List[Edge] = []
        for name, body in services.items():
            labels = body.get("labels", {})
            node_type = labels.get("type", "service")
            node_id = f"{node_type}:{name}"
            properties: Dict = {
                "type": node_type,
                "team": labels.get("team"),
                "oncall": labels.get("oncall"),
            }
            if body.get("ports"):
                try:
                    port = int(str(body["ports"][0]).split(":")[0].strip("\""))
                    properties["port"] = port
                except Exception:
                    pass
            # additional flags
            for key, value in labels.items():
                if key not in {"team", "oncall", "type"}:
                    properties[key] = value
            nodes.append(Node(id=node_id, type=node_type, name=name, properties=properties))

            # depends_on edges
            for dep in body.get("depends_on", []):
                dep_type = services.get(dep, {}).get("labels", {}).get("type", "service")
                edges.append(
                    Edge(
                        id=f"edge:{name}-depends_on-{dep}",
                        type="depends_on",
                        source=node_id,
                        target=f"{dep_type}:{dep}",
                        properties={},
                    )
                )

            # environment edges (URLs -> calls/uses/reads_from)
            env_list = body.get("environment", []) or []
            for env_entry in env_list:
                if not isinstance(env_entry, str) or "=" not in env_entry:
                    continue
                key, value = env_entry.split("=", 1)
                key = key.upper()
                host = _extract_service_name_from_url(value)
                if not host:
                    continue
                edge_type = None
                target_type = "service"
                if "DATABASE" in key or value.startswith("postgres"):
                    edge_type = "reads_from"
                    target_type = "database"
                elif "REDIS" in key:
                    edge_type = "uses"
                    target_type = "cache"
                elif key.endswith("SERVICE_URL") or "SERVICE" in key:
                    edge_type = "calls"
                    target_type = "service"
                if edge_type:
                    edges.append(
                        Edge(
                            id=f"edge:{name}-{edge_type}-{host}",
                            type=edge_type,
                            source=node_id,
                            target=f"{target_type}:{host}",
                            properties={},
                        )
                    )
        return nodes, edges
