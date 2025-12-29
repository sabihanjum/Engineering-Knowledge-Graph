from abc import ABC, abstractmethod
from typing import List, Tuple

from graph.models import Node, Edge


class Connector(ABC):
    """Base connector interface."""

    @abstractmethod
    def load(self) -> Tuple[List[Node], List[Edge]]:
        raise NotImplementedError
