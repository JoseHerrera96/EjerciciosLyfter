import csv
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from Logic import FinanceManager
from Models import Category, Movement
from Persistence import JSONRepository
from Validations import validate_color


class FinanceManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        base = Path(self.temp.name)
        self.repository = JSONRepository(base / "categories.json", base / "movements.json")
        self.manager = FinanceManager(self.repository)

    def tearDown(self): self.temp.cleanup()

    def test_category_round_trip(self):
        data = Category("Food", "#FFA500").to_dict()
        self.assertEqual(Category.from_dict(data).color, "#FFA500")

    def test_movement_round_trip(self):
        movement = Movement("03/07/2025", "Pizza", Decimal("40.00"), "Food", "Expense")
        restored = Movement.from_dict(movement.to_dict())
        self.assertEqual(restored.amount, Decimal("40.00"))

    def test_signed_amount(self):
        expense = Movement("03/07/2025", "Pizza", Decimal("40"), "Food", "Expense")
        income = Movement("03/07/2025", "Salary", Decimal("100"), "Work", "Income")
        self.assertEqual(expense.signed_amount, Decimal("-40"))
        self.assertEqual(income.signed_amount, Decimal("100"))

    def test_duplicate_category_is_case_insensitive(self):
        self.manager.add_category("Food", "#FFA500")
        with self.assertRaises(ValueError): self.manager.add_category("food", "#000000")

    def test_movement_requires_category(self):
        with self.assertRaises(ValueError): self.manager.add_movement("Salary", "100", "Work", "Income", "01/01/2025")

    def test_unknown_category_is_rejected(self):
        self.manager.add_category("Food", "#FFA500")
        with self.assertRaises(ValueError): self.manager.add_movement("Bus", "2", "Transport", "Expense", "01/01/2025")

    def test_future_date_is_rejected(self):
        self.manager.add_category("Work", "#00FF00")
        future = (date.today() + timedelta(days=1)).strftime("%d/%m/%Y")
        with self.assertRaises(ValueError): self.manager.add_movement("Salary", "100", "Work", "Income", future)

    def test_inclusive_filter_and_totals(self):
        self.manager.add_category("Food", "#FFA500")
        self.manager.add_movement("Salary", "1200", "Food", "Income", "02/07/2025")
        self.manager.add_movement("Pizza", "40", "Food", "Expense", "03/07/2025")
        selected = self.manager.filter_by_date_range("02/07/2025", "03/07/2025")
        totals = self.manager.calculate_totals(selected)
        self.assertEqual(len(selected), 2)
        self.assertEqual(totals, {"income": Decimal("1200.00"), "expenses": Decimal("40.00"), "balance": Decimal("1160.00")})

    def test_persistence_round_trip(self):
        self.manager.add_category("Food", "#FFA500")
        self.manager.add_movement("Pizza", "40", "Food", "Expense", "03/07/2025")
        restored = FinanceManager(self.repository)
        self.assertEqual(restored.movements[0].amount, Decimal("40.00"))

    def test_invalid_color(self):
        with self.assertRaises(ValueError): validate_color("orange")

    def test_csv_export_contains_totals(self):
        self.manager.add_category("Food", "#FFA500")
        self.manager.add_movement("Pizza", "40", "Food", "Expense", "03/07/2025")
        path = Path(self.temp.name) / "export.csv"
        self.manager.export_to_csv(path)
        self.assertIn("Net Balance", path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__": unittest.main()
