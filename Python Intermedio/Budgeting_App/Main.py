from pathlib import Path
from Interface import FinanceApp 
from Logic import FinanceManager
from Persistence import JSONRepository


def main() -> None:
    base_path = Path(__file__).resolve().parent
    repository = JSONRepository(base_path / "data" / "categories.json", base_path / "data" / "movements.json")
    manager = FinanceManager(repository)
    FinanceApp(manager).run()


if __name__ == "__main__":
    main()
