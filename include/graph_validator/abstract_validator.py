from abc import ABC, abstractmethod
from .data_structures import GraphData, MapData, ValidationResult


class AbstractValidator (ABC):
    def __init__(self):
        super().__init__()

    def get_name(self) -> str:
        return self.__class__.__name__

    @abstractmethod
    def validate(self, graph: GraphData, map: MapData) -> ValidationResult:
        pass
