# API And Agent Schema Reference

## Purpose

This document defines the expected data contract between the conversational agent and the inventory API.

It covers:

- how the agent should format tool arguments before calling the API
- how the API should accept request bodies and query parameters
- how the API should format success and error responses
- how inventory and alert data should be represented

## Shared Conventions

### Content Type

- Request bodies should use JSON.
- Response bodies should use JSON.

### Location Values

Accepted store locations:

- `downtown`
- `riverside`

Notes:

- The API may normalize user-facing names like `Downtown` and `Riverside` into lowercase canonical values.
- The agent should prefer sending lowercase canonical values.

### Unit Values

Stored units should use canonical plural forms.

Examples:

- `bags`
- `cartons`
- `gallons`
- `bottles`
- `tins`
- `sachets`
- `cups`
- `lids`
- `sleeves`
- `sheets`
- `sticks`
- `packets`
- `units`

The agent may interpret singular or plural user phrasing, but the API should persist normalized canonical values.

## Inventory Record Schema

This is the canonical product shape stored in `data/products.csv` and returned by the API.

```json
{
  "id": 1,
  "name": "Arabica Espresso Beans",
  "downtown_quantity": 14,
  "riverside_quantity": 10,
  "unit": "bags"
}
```

Field definitions:

- `id`
  - integer
  - unique product-row identifier
- `name`
  - string
  - unique product name within the catalog
- `downtown_quantity`
  - integer or float
  - current stock for the Downtown store
- `riverside_quantity`
  - integer or float
  - current stock for the Riverside store
- `unit`
  - string
  - canonical plural unit

## Agent Tool Argument Schemas

The agent should define API-facing tools with typed arguments similar to the following.

### `list_inventory`

Purpose:

- Return the full inventory catalog

Arguments:

```json
{}
```

### `add_product`

Purpose:

- Create a new tracked product

Arguments:

```json
{
  "name": "Cinnamon Syrup",
  "quantity": 12,
  "unit": "bottles",
  "location": "downtown"
}
```

Rules:

- `location` is required because the first quantity must be assigned to a specific store.
- The API should initialize the other store's quantity to `0`.
- If the product already exists, the API should reject creation and return a descriptive duplicate message.

### `update_stock`

Purpose:

- Apply a stock delta to one store's quantity for an existing product row

Arguments:

```json
{
  "product_id": 5,
  "location": "riverside",
  "delta_value": -4
}
```

Rules:

- `product_id` identifies the single product row.
- `location` determines whether the API updates `downtown_quantity` or `riverside_quantity`.
- Positive `delta_value` means incoming stock.
- Negative `delta_value` means outgoing stock.
- If the user did not specify a store, the agent should ask a follow-up before calling this tool.

### `get_low_stock_alerts`

Purpose:

- Return low-stock results for either one store or the company overall

Arguments for store-specific alert check:

```json
{
  "scope": "store",
  "location": "downtown",
  "threshold": 10
}
```

Arguments for company-wide alert check:

```json
{
  "scope": "company",
  "threshold": 10
}
```

Rules:

- `scope` should be either `store` or `company`.
- `location` is required when `scope` is `store`.
- `location` should be omitted when `scope` is `company`.
- `threshold` may be omitted by the agent to use the API default.

## API Endpoint Schemas

### `GET /inventory`

Purpose:

- Return the full product catalog

Request:

- No request body

Successful response:

```json
{
  "items": [
    {
      "id": 1,
      "name": "Arabica Espresso Beans",
      "downtown_quantity": 14,
      "riverside_quantity": 10,
      "unit": "bags"
    }
  ],
  "count": 1
}
```

### `POST /inventory`

Purpose:

- Create a new product row

Request body:

```json
{
  "name": "Cinnamon Syrup",
  "quantity": 12,
  "unit": "bottles",
  "location": "downtown"
}
```

Field rules:

- `name`: string, required
- `quantity`: number, required
- `unit`: string, required
- `location`: string, required

Behavior rules:

- If `location` is `downtown`, initialize:
  - `downtown_quantity = quantity`
  - `riverside_quantity = 0`
- If `location` is `riverside`, initialize:
  - `downtown_quantity = 0`
  - `riverside_quantity = quantity`
- Reject duplicate product names
- Normalize `unit` before persistence

Successful response:

```json
{
  "message": "Product created successfully.",
  "item": {
    "id": 36,
    "name": "Cinnamon Syrup",
    "downtown_quantity": 12,
    "riverside_quantity": 0,
    "unit": "bottles"
  }
}
```

Duplicate response example:

```json
{
  "error": "duplicate_product",
  "message": "Cinnamon Syrup is already being tracked."
}
```

### `PATCH /inventory/{product_id}`

Purpose:

- Update one store quantity on an existing product row

Path parameter:

- `product_id`
  - integer
  - identifies the single product row

Request body:

```json
{
  "location": "riverside",
  "delta_value": -4
}
```

Field rules:

- `location`: string, required
- `delta_value`: number, required

Behavior rules:

- `location` determines whether the API updates `downtown_quantity` or `riverside_quantity`
- `delta_value > 0` increases stock
- `delta_value < 0` decreases stock
- The API should return the updated product record

Successful response:

```json
{
  "message": "Stock updated successfully.",
  "item": {
    "id": 5,
    "name": "Oat Milk",
    "downtown_quantity": 28,
    "riverside_quantity": 16,
    "unit": "cartons"
  },
  "updated_location": "riverside",
  "delta_value": -4
}
```

### `GET /inventory/alerts`

Purpose:

- Return low-stock alerts either for one store or across the company

Store-specific query example:

```text
/inventory/alerts?scope=store&location=downtown&threshold=10
```

Company-wide query example:

```text
/inventory/alerts?scope=company&threshold=10
```

Query rules:

- `scope` is required
- `scope` must be `store` or `company`
- `location` is required when `scope=store`
- `threshold` is optional

Store-specific success response:

```json
{
  "scope": "store",
  "location": "downtown",
  "threshold": 10,
  "message": "These products are running low at Downtown.",
  "items": [
    {
      "id": 15,
      "name": "Matcha Powder",
      "quantity": 4,
      "unit": "tins"
    }
  ]
}
```

Company-wide success response:

```json
{
  "scope": "company",
  "threshold": 10,
  "message": "These products are low across the company.",
  "items": [
    {
      "id": 15,
      "name": "Matcha Powder",
      "downtown_quantity": 4,
      "riverside_quantity": 2,
      "total_quantity": 6,
      "unit": "tins"
    }
  ]
}
```

## Error Response Schema

Recommended error shape for all API failures:

```json
{
  "error": "error_code",
  "message": "Human-readable description of what went wrong."
}
```

Examples:

### Product Not Found

```json
{
  "error": "product_not_found",
  "message": "No product was found for id 999."
}
```

### Missing Location

```json
{
  "error": "missing_location",
  "message": "A store location is required for this operation."
}
```

### Invalid Location

```json
{
  "error": "invalid_location",
  "message": "Location must be one of: downtown, riverside."
}
```

### Duplicate Product

```json
{
  "error": "duplicate_product",
  "message": "Oat Milk is already being tracked."
}
```

### Invalid Unit

```json
{
  "error": "invalid_unit",
  "message": "Unit could not be normalized to a supported canonical value."
}
```

## Agent Response Formatting Guidance

After receiving API responses, the agent should answer in direct natural language rather than echoing raw JSON.

Examples:

- API result:
  - Oat Milk updated at Riverside with `delta_value = -4`
- Good agent reply:
  - "Updated Riverside oat milk stock. Riverside now has 16 cartons remaining."

- API result:
  - store-specific low-stock alert for Downtown
- Good agent reply:
  - "Downtown is running low on Matcha Powder with 4 tins left."

- API result:
  - company-wide low-stock alert
- Good agent reply:
  - "Across both stores, Matcha Powder is low overall with 6 tins total remaining."

## Logging Guidance

The conversation log should preserve event messages verbatim.

Recommended event handling:

- log raw user input as entered
- log tool-call intent clearly
- log tool results without rewriting their meaning
- log final assistant replies as delivered to the user
