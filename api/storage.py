import csv
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Union

PRODUCT_FIELDNAMES = [
    "id",
    "name",
    "downtown_quantity",
    "riverside_quantity",
    "unit",
]

LOG_FIELDNAMES = ["actor", "message", "tool_call", "timestamp"]


@dataclass
class ProductRecord:
    id: int
    name: str
    downtown_quantity: float
    riverside_quantity: float
    unit: str

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "downtown_quantity": self.downtown_quantity,
            "riverside_quantity": self.riverside_quantity,
            "unit": self.unit,
        }


class StorageError(Exception):
    pass


def _parse_quantity(value: str, row_number: int, field: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise StorageError(
            f"Malformed quantity in row {row_number}, field '{field}': {value!r}"
        ) from exc


def load_products(path: Union[str, Path]) -> list[ProductRecord]:
    path = Path(path)
    if not path.exists():
        return []

    products: list[ProductRecord] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise StorageError(f"Missing header row in {path}")

        for row_number, row in enumerate(reader, start=2):
            try:
                product_id = int(row["id"])
                name = row["name"].strip()
                unit = row["unit"].strip()
            except (KeyError, TypeError, ValueError) as exc:
                raise StorageError(f"Malformed row {row_number} in {path}") from exc

            if not name or not unit:
                raise StorageError(f"Malformed row {row_number} in {path}")

            products.append(
                ProductRecord(
                    id=product_id,
                    name=name,
                    downtown_quantity=_parse_quantity(
                        row["downtown_quantity"], row_number, "downtown_quantity"
                    ),
                    riverside_quantity=_parse_quantity(
                        row["riverside_quantity"], row_number, "riverside_quantity"
                    ),
                    unit=unit,
                )
            )

    return products


def save_products(path: Union[str, Path], products: list[ProductRecord]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = path.with_suffix(path.suffix + ".tmp")
    with temp_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=PRODUCT_FIELDNAMES)
        writer.writeheader()
        for product in products:
            row = product.to_dict()
            writer.writerow(row)

    os.replace(temp_path, path)


def ensure_conversation_log(path: Union[str, Path]) -> None:
    path = Path(path)
    if path.exists():
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=LOG_FIELDNAMES)
        writer.writeheader()


def append_log_row(
    path: Union[str, Path],
    actor: str,
    message: str,
    tool_call: str = "",
    timestamp: str | None = None,
) -> None:
    ensure_conversation_log(path)
    if timestamp is None:
        timestamp = datetime.now(timezone.utc).isoformat()

    with Path(path).open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=LOG_FIELDNAMES)
        writer.writerow(
            {
                "actor": actor,
                "message": message,
                "tool_call": tool_call,
                "timestamp": timestamp,
            }
        )
