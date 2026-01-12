from dataclasses import dataclass, field
from typing import Dict, Union, List
import math


@dataclass
class Point2D:
    x: float = field(default=0.0)
    y: float = field(default=0.0)


@dataclass
class Node:
    id: int = field(default_factory=int)
    position: Point2D = field(default_factory=Point2D)


@dataclass
class Edge:
    id: int = field(default_factory=int)
    start_node: Node = field(default_factory=Node)
    end_node: Node = field(default_factory=Node)
    origin_node: Union[Node, None] = field(default=None)

    def length(self) -> float:
        if not self.origin_node:
            return math.hypot(self.start_node.position.x - self.end_node.position.x,
                              self.start_node.position.y - self.end_node.position.y)
        else:
            radius = math.hypot(self.start_node.position.x - self.origin_node.position.x,
                                self.start_node.position.y - self.origin_node.position.y)
            phi = math.acos(1 - (math.pow(math.hypot(self.start_node.position.x - self.end_node.position.x,
                                                     self.start_node.position.y - self.end_node.position.y), 2) / (2*radius*radius)))
            return radius * phi


@dataclass
class Zone:
    polygon: List[Point2D] = field(default_factory=list)


@dataclass
class GraphData:
    nodes: Dict[int, Node] = field(default_factory=dict)
    edges: Dict[int, Edge] = field(default_factory=dict)


@dataclass
class MapData:
    zones: Dict[str, Zone] = field(default_factory=dict)


@dataclass
class ValidationResult:
    success: bool = field(default=True)
    message: str = field(default_factory=str)
