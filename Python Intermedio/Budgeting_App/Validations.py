from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import re

DATE_FORMAT = "%d/%m/%Y"


def validate_text(value: str, field_name: str = "Text", min_length: int = 2, max_length: int = 60) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text")
    value = value.strip()
    if not value:
        raise ValueError(f"{field_name} is required")
    if len(value) < min_length or len(value) > max_length:
        raise ValueError(f"{field_name} must contain between {min_length} and {max_length} characters")
    return value


def validate_amount(value) -> Decimal:
    if isinstance(value, bool) or (isinstance(value, str) and not value.strip()):
        raise ValueError("The amount must be a valid number")
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("The amount must be a valid number")
    if not amount.is_finite() or amount <= 0:
        raise ValueError("The amount must be greater than zero")
    return amount.quantize(Decimal("0.01"))


def convert_date(value: str) -> date:
    if not isinstance(value, str):
        raise ValueError("The date must use dd/mm/yyyy format")
    try:
        return datetime.strptime(value.strip(), DATE_FORMAT).date()
    except ValueError as error:
        raise ValueError("The date must use dd/mm/yyyy format") from error


def validate_date(value: str) -> str:
    movement_date = convert_date(value)
    if movement_date > date.today():
        raise ValueError("The movement date cannot be in the future")
    return movement_date.strftime(DATE_FORMAT)


def validate_date_range(start_date: str, end_date: str) -> tuple[date, date]:
    start = convert_date(start_date)
    end = convert_date(end_date)
    if start > end:
        raise ValueError("The start date cannot be later than the end date")
    return start, end


def validate_color(value: str) -> str:
    if not isinstance(value, str) or re.fullmatch(r"#[0-9A-Fa-f]{6}", value.strip()) is None:
        raise ValueError("The color must use #RRGGBB format")
    return value.strip().upper()
