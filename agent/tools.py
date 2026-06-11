import json
from typing import Any

import httpx
from pydantic import BaseModel, Field, ValidationError

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "list_inventory",
            "description": "Return the full inventory catalog for all stores.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "add_product",
            "description": "Create a new tracked product at a specific store location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "quantity": {"type": "number"},
                    "unit": {"type": "string"},
                    "location": {
                        "type": "string",
                        "description": "Store location: downtown or riverside.",
                    },
                },
                "required": ["name", "quantity", "unit", "location"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "update_stock",
            "description": (
                "Apply a stock delta to one store for an existing product. "
                "Use a positive delta for incoming stock and a negative delta for outgoing stock."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {"type": "integer"},
                    "location": {
                        "type": "string",
                        "description": "Store location: downtown or riverside.",
                    },
                    "delta_value": {"type": "number"},
                },
                "required": ["product_id", "location", "delta_value"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_low_stock_alerts",
            "description": (
                "Return low-stock alerts for one store or across the whole company."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "scope": {
                        "type": "string",
                        "enum": ["store", "company"],
                    },
                    "location": {
                        "type": "string",
                        "description": "Required when scope is store.",
                    },
                    "threshold": {
                        "type": "number",
                        "description": "Optional low-stock threshold.",
                    },
                },
                "required": ["scope"],
                "additionalProperties": False,
            },
        },
    },
]


class AddProductArgs(BaseModel):
    name: str
    quantity: float
    unit: str
    location: str


class UpdateStockArgs(BaseModel):
    product_id: int
    location: str
    delta_value: float


class LowStockAlertsArgs(BaseModel):
    scope: str
    location: str | None = None
    threshold: float | None = None


class ToolExecutionError(Exception):
    pass


def _compact_response(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        payload = {"message": response.text}

    return json.dumps(
        {
            "status_code": response.status_code,
            "body": payload,
        },
        separators=(",", ":"),
    )


def execute_tool(
    name: str,
    arguments: dict[str, Any] | str,
    client: httpx.Client,
    base_url: str,
) -> str:
    if isinstance(arguments, str):
        try:
            parsed_arguments = json.loads(arguments)
        except json.JSONDecodeError as exc:
            raise ToolExecutionError("Tool arguments were not valid JSON.") from exc
    else:
        parsed_arguments = arguments

    try:
        if name == "list_inventory":
            response = client.get(f"{base_url}/inventory")
            return _compact_response(response)

        if name == "add_product":
            args = AddProductArgs.model_validate(parsed_arguments)
            response = client.post(
                f"{base_url}/inventory",
                json=args.model_dump(),
            )
            return _compact_response(response)

        if name == "update_stock":
            args = UpdateStockArgs.model_validate(parsed_arguments)
            response = client.patch(
                f"{base_url}/inventory/{args.product_id}",
                json={
                    "location": args.location,
                    "delta_value": args.delta_value,
                },
            )
            return _compact_response(response)

        if name == "get_low_stock_alerts":
            args = LowStockAlertsArgs.model_validate(parsed_arguments)
            params: dict[str, Any] = {"scope": args.scope}
            if args.location is not None:
                params["location"] = args.location
            if args.threshold is not None:
                params["threshold"] = args.threshold
            response = client.get(f"{base_url}/inventory/alerts", params=params)
            return _compact_response(response)

        raise ToolExecutionError(f"Unknown tool: {name}")
    except ValidationError as exc:
        raise ToolExecutionError(f"Invalid tool arguments: {exc}") from exc
    except httpx.HTTPError as exc:
        raise ToolExecutionError(f"API request failed: {exc}") from exc
