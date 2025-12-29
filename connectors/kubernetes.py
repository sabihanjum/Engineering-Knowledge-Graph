import os
import re
from typing import List, Tuple
import yaml

from graph.models import Node, Edge
from .base import Connector


def _service_name_from_url(url: str) -> str:
    without_proto = re.sub(r"^[a-zA-Z]+://", "", url)
    host = without_proto.split(".")[0]
    return host


class KubernetesConnector(Connector):
    def __init__(self, file_path: str = "./data/k8s-deployments.yaml") -> None:
        self.file_path = file_path

    def load(self) -> Tuple[List[Node], List[Edge]]:
        if not os.path.exists(self.file_path):
            return [], []
        with open(self.file_path, "r", encoding="utf-8") as f:
            docs = list(yaml.safe_load_all(f))
        nodes: List[Node] = []
        edges: List[Edge] = []
        for doc in docs:
            if not isinstance(doc, dict):
                continue
            kind = doc.get("kind")
            metadata = doc.get("metadata", {})
            name = metadata.get("name")
            labels = metadata.get("labels", {})
            namespace = metadata.get("namespace")
            if kind == "Deployment":
                node_id = f"service:{name}"
                properties = {
                    "type": "service",
                    "team": labels.get("team"),
                    "namespace": namespace,
                    "replicas": doc.get("spec", {}).get("replicas"),
                }
                nodes.append(Node(id=node_id, type="service", name=name, properties=properties))
                containers = doc.get("spec", {}).get("template", {}).get("spec", {}).get("containers", [])
                for container in containers:
                    env_list = container.get("env", [])
                    for env in env_list:
                        key = env.get("name", "").upper()
                        value = env.get("value") or ""
                        host = _service_name_from_url(value) if value else None
                        if not host:
                            continue
                        edge_type = None
                        target_type = "service"
                        if "DATABASE" in key or value.startswith("postgres"):
                            edge_type = "reads_from"
                            target_type = "database"
                        elif "SERVICE" in key:
                            edge_type = "calls"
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
            elif kind == "Service":
                node_id = f"service:{name}"
                properties = {
                    "type": "service",
                    "namespace": namespace,
                }
                nodes.append(Node(id=node_id, type="service", name=name, properties=properties))
        return nodes, edges
