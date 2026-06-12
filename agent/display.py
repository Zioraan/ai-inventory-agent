import json
from typing import Any

from rich.table import Table


def _format_quantity(value: float | int) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def build_table_from_tool_result(tool_name: str, tool_result: str) -> Table | None:
    try:
        payload = json.loads(tool_result)
    except json.JSONDecodeError:
        return None

    if payload.get("status_code") != 200:
        return None

    body = payload.get("body")
    if not isinstance(body, dict):
        return None

    if tool_name == "list_inventory":
        return _build_inventory_table(body)
    if tool_name == "get_low_stock_alerts":
        return _build_alerts_table(body)

    return None


def _build_inventory_table(body: dict[str, Any]) -> Table | None:
    items = body.get("items")
    if not isinstance(items, list) or not items:
        return None

    table = Table(
        title=f"Inventory ({body.get('count', len(items))} products)",
        show_header=True,
        header_style="bold cyan",
    )
    table.add_column("ID", justify="right", style="dim", width=4)
    table.add_column("Product", min_width=20)
    table.add_column("Downtown", justify="right")
    table.add_column("Riverside", justify="right")
    table.add_column("Unit", justify="left")

    for item in items:
        table.add_row(
            str(item.get("id", "")),
            str(item.get("name", "")),
            _format_quantity(item.get("downtown_quantity", 0)),
            _format_quantity(item.get("riverside_quantity", 0)),
            str(item.get("unit", "")),
        )

    return table


def _build_alerts_table(body: dict[str, Any]) -> Table | None:
    items = body.get("items")
    if not isinstance(items, list):
        return None

    scope = body.get("scope", "store")
    title = body.get("message", "Low-stock alerts")

    if scope == "company":
        table = Table(title=title, show_header=True, header_style="bold yellow")
        table.add_column("ID", justify="right", style="dim", width=4)
        table.add_column("Product", min_width=20)
        table.add_column("Downtown", justify="right")
        table.add_column("Riverside", justify="right")
        table.add_column("Total", justify="right")
        table.add_column("Unit")

        for item in items:
            table.add_row(
                str(item.get("id", "")),
                str(item.get("name", "")),
                _format_quantity(item.get("downtown_quantity", 0)),
                _format_quantity(item.get("riverside_quantity", 0)),
                _format_quantity(item.get("total_quantity", 0)),
                str(item.get("unit", "")),
            )
        return table

    table = Table(title=title, show_header=True, header_style="bold yellow")
    table.add_column("ID", justify="right", style="dim", width=4)
    table.add_column("Product", min_width=20)
    table.add_column("Quantity", justify="right")
    table.add_column("Unit")

    for item in items:
        table.add_row(
            str(item.get("id", "")),
            str(item.get("name", "")),
            _format_quantity(item.get("quantity", 0)),
            str(item.get("unit", "")),
        )

    return table
