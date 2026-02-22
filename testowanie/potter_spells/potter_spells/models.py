from dataclasses import dataclass


@dataclass(frozen=True)
class Spell:
    index: int
    name: str
    use: str
    category: str
    favourite: bool = False