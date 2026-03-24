from typing import Dict, List
from app.core.fact import Fact
from app.memory.memory_base import MemoryBase


class InMemoryMemory(MemoryBase):
    def __init__(self):
        self._store: Dict[str, List[Fact]] = {}

    def store(self, fact: Fact) -> None:
        self._store.setdefault(fact.key(), []).append(fact)

    def query(self, key: str) -> List[Fact]:
        return list(self._store.get(key, []))