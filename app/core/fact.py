from dataclasses import dataclass, field
from typing import Optional, Dict, Any, Tuple


@dataclass(frozen=True)
class Fact:
    subject: str
    predicate: str
    object: str
    time: Optional[str] = None
    time_window: Optional[Tuple[str, str]] = None
    location: Optional[str] = None
    source: Optional[str] = None
    confidence: float = 1.0
    polarity: str = "asserted"
    meta: Dict[str, Any] = field(default_factory=dict)

    def key(self) -> str:
        """A canonical key to compare facts with similar intent."""
        return f"{self.subject}|{self.predicate}"