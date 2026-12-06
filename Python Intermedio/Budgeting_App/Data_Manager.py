import json
from pathlib import Path

from Models import Budget, Category, Movement

DATA_FOLDER = Path(__file__).parent / "data"
CATEGORY_PATH = DATA_FOLDER / "categories.json"
MOVEMENT_PATH = DATA_FOLDER / "movements.json"


def save_data(
    manager,
    category_path=CATEGORY_PATH,
    movement_path=MOVEMENT_PATH
):
    """Save all categories and movements."""

    save_categories(manager.categories,category_path)

    save_movements(manager.movements, movement_path)


def load_data(
    manager,
    category_path=CATEGORY_PATH,
    movement_path=MOVEMENT_PATH
):
    """Load the files into the manager."""

    manager.categories = load_categories(category_path)

    manager.movements = load_movements(manager,movement_path)


def save_categories(
    categories,
    path=CATEGORY_PATH
):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = []

    for category in categories:
        data.append({"name": category.name})

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data,file,ensure_ascii=False,indent=4)


def load_categories(path=CATEGORY_PATH):
    path = Path(path)

    if not path.exists():
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        raise ValueError("Unable to load categories") from error

    categories = []

    for category_data in data:
        category = Category(name=category_data["name"])

        categories.append(category)

    return categories


def save_movements(
    movements,
    path=MOVEMENT_PATH
):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    data = []

    for movement in movements:
        data.append(
            {
                "title": movement.title,
                "amount": movement.amount,
                "category": movement.category.name,
                "type": movement.type
            }
        )

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data,file,ensure_ascii=False,indent=4)


def load_movements(
    manager,
    path=MOVEMENT_PATH
):
    path = Path(path)

    if not path.exists():
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        raise ValueError("Unable to load movements") from error

    movements = []

    for movement_data in data:
        category = manager.find_category(
            movement_data["category"]
        )

        # Do not load movements with missing categories.
        if category is None:
            continue

        movement = Movement(
            title=movement_data["title"],
            amount=float(movement_data["amount"]),
            category=category,
            type=movement_data["type"]
        )

        movements.append(movement)

    return movements