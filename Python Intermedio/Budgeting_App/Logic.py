import csv
from decimal import Decimal
from Models import Budget, Category, Movement
from Persistence import JSONRepository
from Validations import convert_date, validate_amount, validate_color, validate_date, validate_date_range, validate_text


class FinanceManager:
    """Coordinate validation, domain models, persistence, filtering, and export."""

    def __init__(self, repository: JSONRepository) -> None:
        self.repository = repository
        self.budget = Budget()
        self.load()

    @property
    def categories(self):
        return self.budget.categories

    @property
    def movements(self):
        return self.budget.movements

    def load(self) -> None:
        categories, movements = self.repository.load()
        self.budget = Budget(categories, movements)

    def save(self) -> None:
        self.repository.save(self.categories, self.movements)

    def add_category(self, name: str, color: str) -> Category:
        category = Category(validate_text(name, "Category name", 2, 40), validate_color(color))
        self.budget.add_category(category)
        self.save()
        return category

    def category_exists(self, name: str) -> bool:
        return self.budget.category_exists(name)

    def find_category(self, name: str) -> Category | None:
        return self.budget.get_category(name)

    def add_movement(self, title, amount, category, movement_type, movement_date) -> Movement:
        if not self.categories:
            raise ValueError("Create a category before adding movements")
        title = validate_text(title, "Title", 2, 60)
        amount = validate_amount(amount)
        category = validate_text(category, "Category", 1, 40)
        existing = self.find_category(category)
        if existing is None:
            raise ValueError("The selected category does not exist")
        if movement_type not in {"Income", "Expense"}:
            raise ValueError("The movement type must be Income or Expense")
        movement = Movement(validate_date(movement_date), title, amount, existing.name, movement_type)
        self.budget.add_movement(movement)
        self.save()
        return movement

    def filter_by_date_range(self, start_date: str, end_date: str) -> list[Movement]:
        start, end = validate_date_range(start_date, end_date)
        return [movement for movement in self.movements if start <= convert_date(movement.date) <= end]

    def calculate_totals(self, movements=None) -> dict[str, Decimal]:
        selected = self.movements if movements is None else list(movements)
        income = sum((m.amount for m in selected if m.movement_type == "Income"), Decimal("0.00"))
        expenses = sum((m.amount for m in selected if m.movement_type == "Expense"), Decimal("0.00"))
        return {"income": income, "expenses": expenses, "balance": income - expenses}

    def get_category_color(self, category_name: str) -> str:
        category = self.find_category(category_name)
        return category.color if category else "#FFFFFF"

    def export_to_csv(self, file_path) -> None:
        totals = self.calculate_totals()
        with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Date", "Title", "Amount", "Category", "Movement Type"])
            for movement in self.movements:
                writer.writerow([movement.date, movement.title, f"{movement.amount:.2f}", movement.category, movement.movement_type])
            writer.writerow([])
            writer.writerow(["Total Income", f"{totals['income']:.2f}"])
            writer.writerow(["Total Expenses", f"{totals['expenses']:.2f}"])
            writer.writerow(["Net Balance", f"{totals['balance']:.2f}"])
