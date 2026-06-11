# AI Inventory Agent

This repository contains the planning artifacts and seed data for a conversational inventory agent for a small coffee business with two physical locations.

The implementation has not been built yet. This README defines the proposed repository architecture so the next implementation agent knows where each responsibility and each type of data should live.

## Project Intent

The finished system should let staff talk naturally about inventory changes and inventory questions, for example:

- "We just received 12 cartons of oat milk at Downtown."
- "We sold 4 croissants at Riverside."
- "What is running low?"

The project has two required runtime parts:

1. A FastAPI inventory API
2. A Groq-backed Python agent that uses tool calling against that API

## Proposed Repository Architecture

```text
ai-inventory-agent/
|-- agent.py
|-- api/
|   |-- __init__.py
|   |-- app.py
|   |-- routes.py
|   |-- schemas.py
|   |-- services.py
|   `-- storage.py
|-- agent/
|   |-- __init__.py
|   |-- cli.py
|   |-- client.py
|   |-- logger.py
|   |-- loop.py
|   `-- tools.py
|-- config/
|   |-- __init__.py
|   `-- settings.py
|-- data/
|   |-- products.csv
|   `-- conversation_log.csv
|-- tests/
|   |-- test_api.py
|   |-- test_storage.py
|   |-- test_agent_loop.py
|   `-- test_logging.py
|-- AGENT_CONTEXT.md
|-- SPECS.md
`-- requirements.txt
```

## What Goes Where

### Root Files

- `agent.py`
  - Thin entry point only.
  - Should launch the CLI or interactive loop.
  - Should not contain the full implementation.
- `README.md`
  - Human-facing project overview and run instructions.
- `SPECS.md`
  - Technical build spec, package choices, env vars, and architecture decisions.
- `AGENT_CONTEXT.md`
  - Handoff context for another implementation agent.
- `requirements.txt`
  - Python dependencies.

### `api/`

This package should hold all HTTP-facing inventory service logic.

- `api/app.py`
  - Create the FastAPI app.
  - Register routes and any application-level setup.
- `api/routes.py`
  - Define endpoint handlers for `/inventory`, `/inventory/{product_id}`, and `/inventory/alerts`.
- `api/schemas.py`
  - Pydantic models for request and response payloads.
- `api/services.py`
  - Inventory business rules.
  - Example: create product, apply delta updates, compute low-stock results.
- `api/storage.py`
  - CSV read and write operations.
  - File-path handling.
  - Persistence helpers.

### `agent/`

This package should hold the manual LLM agent workflow.

- `agent/cli.py`
  - Typer commands and terminal-facing entry points.
- `agent/client.py`
  - Groq client creation and model configuration.
- `agent/tools.py`
  - Tool definitions exposed to the LLM.
  - Tool-to-endpoint mapping.
- `agent/loop.py`
  - Observe -> Think -> Act -> Update -> Repeat orchestration.
  - Conversation history management.
- `agent/logger.py`
  - Append-only writing to `data/conversation_log.csv`.

### `config/`

- `config/settings.py`
  - Pydantic Settings model.
  - Environment variables, defaults, and path configuration.

### `data/`

This directory should hold persistent runtime data rather than mixing it into the repository root.

- `data/products.csv`
  - Inventory source of truth.
  - One row per product.
  - Each store's stock is tracked in separate quantity columns on the same row.
  - Current seed data already exists here.
- `data/conversation_log.csv`
  - Append-only runtime log for user, agent, and tool events.
  - Can be created on first run if not present initially.

### `tests/`

- `tests/test_api.py`
  - Endpoint behavior tests.
- `tests/test_storage.py`
  - CSV persistence tests.
- `tests/test_agent_loop.py`
  - Multi-step loop and tool-selection tests.
- `tests/test_logging.py`
  - Conversation log creation and append-only behavior tests.

## Data Rules

### Inventory Data

The inventory file should use a location-aware CSV shape:

- `id`
- `name`
- `downtown_quantity`
- `riverside_quantity`
- `unit`

Storage rule:

- One row per product.
- Store quantities should be stored in dedicated columns.

Current locations in the seed data:

- `Downtown`
- `Riverside`

### Inventory Behavior Decisions

- The API is the only layer that should read from or write to `data/products.csv`.
- The agent should never manipulate CSV files directly; it only carries user intent to the API.
- If a stock-changing user request does not name a store, the agent should ask a follow-up question for the location.
- If a user attempts to create a product that already exists, the API should detect that and inform the user instead of creating a duplicate record.
- Alerts should support both store-specific low-stock checks and company-wide low-stock checks.
- Alert wording should distinguish between store-level low stock and business-wide low stock.
- Units should be stored in canonical plural forms, while the agent may accept close singular or plural phrasing from the user.
- Conversation log entries should preserve message content verbatim.
- For `PATCH /inventory/{product_id}`, `product_id` refers to the single product row and `location` determines whether the API updates `downtown_quantity` or `riverside_quantity`.

### Conversation Log Data

The conversation log should contain:

- `actor`
- `message`
- `tool_call`
- `timestamp`

Storage rules:

- Append-only
- Never overwrite prior sessions
- Store under `data/conversation_log.csv`

## Current Planning Assets

- [AGENT_CONTEXT.md](/D:/CodingProjects/ai-inventory-agent/AGENT_CONTEXT.md)
  - Project background, requirements, and eval criteria
- [SPECS.md](/D:/CodingProjects/ai-inventory-agent/SPECS.md)
  - Technical decisions and implementation expectations
- [data/products.csv](/D:/CodingProjects/ai-inventory-agent/data/products.csv)
  - Seed inventory for both locations

## Expected Run Commands

The implementation agent should preserve the following command interface so there is no ambiguity about how the project is meant to be started.

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run The FastAPI API

Expected command:

```bash
uvicorn api.app:app --reload
```

Expected behavior:

- Starts the inventory API locally
- Uses the FastAPI app object exposed as `app` from `api/app.py`
- Defaults to the local development server on `http://127.0.0.1:8000`

### Run The Agent

Expected command:

```bash
python agent.py
```

Expected behavior:

- Starts the terminal-based conversational inventory agent
- Uses Typer or an equivalent CLI entry flow behind the root `agent.py` launcher
- Connects to the local API using configured settings

### Optional API Docs Check

Expected command:

```bash
python -m webbrowser http://127.0.0.1:8000/docs
```

This is not required for the project, but the FastAPI Swagger UI should be available there during development if the API is implemented conventionally.

## Notes For The Implementation Agent

- Keep `agent.py` thin even though the assignment names it explicitly.
- Keep CSV handling isolated from endpoint handlers.
- Prefer explicit code paths over over-abstracted helpers.
- Respect the requirement to hand-code the agent loop without LangChain, AutoGen, LlamaIndex, or similar frameworks.
- Preserve the expected startup commands documented above unless there is a very strong reason to change them.
