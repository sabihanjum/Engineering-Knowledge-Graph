from dataclasses import dataclass, field
from typing import Dict, Any


@dataclass
class Node:
    id: str
    type: str
    name: str
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Edge:
    id: str
    type: str
    source: str
    target: str
    properties: Dict[str, Any] = field(default_factory=dict)
