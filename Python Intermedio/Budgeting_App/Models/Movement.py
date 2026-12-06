from decimal import Decimal

class Movement:
    """Represent an income or expense movement."""

    VALID_TYPES = {"Income", "Expense"}

    def __init__(self, date: str, title: str, amount: Decimal, category: str, movement_type: str) -> None:
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ValueError("The amount must be greater than zero")
        if movement_type not in self.VALID_TYPES:
            raise ValueError("The movement type must be Income or Expense")
        self.date = date
        self.title = title
        self.amount = amount
        self.category = category
        self.movement_type = movement_type

    @property
    def signed_amount(self) -> Decimal:
        return -self.amount if self.movement_type == "Expense" else self.amount

    def to_dict(self) -> dict[str, str]:
        return {
            "date": self.date,
            "title": self.title,
            "amount": format(self.amount, ".2f"),
            "category": self.category,
            "movement_type": self.movement_type,
        }

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Movement":
        return cls(
            date=data["date"], title=data["title"], amount=Decimal(data["amount"]),
            category=data["category"], movement_type=data["movement_type"],
        )
