# Personal Finance Manager

A desktop personal-finance application built with Python 3.10+, FreeSimpleGUI, JSON persistence, `Decimal`, and `unittest`.

## Install and run

```bash
python -m pip install -r requirements.txt
python main.py
```

## Run tests

```bash
python -m unittest -v
```

## Features

- Separate category, income, and expense windows
- Positive stored expense amounts with signed expense calculations
- Inclusive date filtering in `dd/mm/yyyy` format
- Income, expense, and balance totals
- Category colors applied to table rows
- CSV export with totals
- Automatic saving after changes and at shutdown
- Separate UTF-8 JSON files for categories and movements

## Data

Monetary values are handled with `Decimal` and stored as strings. JSON keys and internal implementation names are English.
