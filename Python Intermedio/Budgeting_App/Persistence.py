import json
from pathlib import Path
from Models import Category, Movement 


class JSONRepository:
    """Persist categories and movements in separate JSON files."""

    def __init__(self, categories_path, movements_path) -> None:
        self.categories_path = Path(categories_path)
        self.movements_path = Path(movements_path)

    @staticmethod
    def _read(path: Path) -> list[dict]:
        if not path.exists():
            return []
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            raise ValueError(f"Unable to load {path.name}") from error
        if not isinstance(data, list):
            raise ValueError(f"{path.name} must contain a JSON list")
        return data

    @staticmethod
    def _write(path: Path, data: list[dict]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

    def load(self) -> tuple[list[Category], list[Movement]]:
        categories = [Category.from_dict(item) for item in self._read(self.categories_path)]
        movements = [Movement.from_dict(item) for item in self._read(self.movements_path)]
        return categories, movements

    def save(self, categories: list[Category], movements: list[Movement]) -> None:
        self._write(self.categories_path, [category.to_dict() for category in categories])
        self._write(self.movements_path, [movement.to_dict() for movement in movements])
