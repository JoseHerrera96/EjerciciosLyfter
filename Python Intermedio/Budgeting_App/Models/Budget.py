from decimal import Decimal
from .Category import Category
from .Movement import Movement


class Budget:
    """Store categories and movements and calculate financial totals."""

    def __init__(self, categories: list[Category] | None = None, movements: list[Movement] | None = None) -> None:
        self.categories = list(categories or [])
        self.movements = list(movements or [])

    def add_category(self, category: Category) -> Category:
        if not isinstance(category, Category):
            raise TypeError("Category must be a Category instance")
        if self.category_exists(category.name):
            raise ValueError("The category already exists")
        self.categories.append(category)
        return category

    def add_movement(self, movement: Movement) -> Movement:
        if not isinstance(movement, Movement):
            raise TypeError("Movement must be a Movement instance")
        if not self.categories:
            raise ValueError("Create a category before adding movements")
        if not self.category_exists(movement.category):
            raise ValueError("The selected category does not exist")
        self.movements.append(movement)
        return movement

    def category_exists(self, name: str) -> bool:
        return self.get_category(name) is not None

    def get_category(self, name: str) -> Category | None:
        if not isinstance(name, str) or not name.strip():
            return None
        target = name.strip().casefold()
        return next((category for category in self.categories if category.name.strip().casefold() == target), None)

    def total_income(self) -> Decimal:
        return sum((m.amount for m in self.movements if m.movement_type == "Income"), Decimal("0.00"))

    def total_expenses(self) -> Decimal:
        return sum((m.amount for m in self.movements if m.movement_type == "Expense"), Decimal("0.00"))

    def net_balance(self) -> Decimal:
        return self.total_income() - self.total_expenses()
