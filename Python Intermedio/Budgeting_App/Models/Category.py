
class Category:
    """Represent a movement category and its display color."""

    def __init__(self, name: str, color: str) -> None:
        self.name = name
        self.color = color

    def to_dict(self) -> dict[str, str]:
        return {"name": self.name, "color": self.color}

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Category":
        return cls(name=data["name"], color=data["color"])
