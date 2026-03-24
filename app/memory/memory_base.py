from abc import ABC, abstractmethod
from typing import List
from app.core.fact import Fact


class MemoryBase(ABC):
    @abstractmethod
    def store(self, fact: Fact) -> None:
        ...

    @abstractmethod
    def query(self, key: str) -> List[Fact]:
        ...