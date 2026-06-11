# Inventory Agent Specifications

## Overview

This document defines the technical specifications for the coffee-chain inventory agent project.

The system must support natural-language inventory operations for a small coffee supply business with two locations. Staff should be able to report stock changes and ask inventory questions conversationally. The system must respond through a terminal-based agent workflow and persist inventory state in CSV files.

This project has two required runtime components:

1. A FastAPI inventory service
2. A Groq-backed Python agent that uses LLM tool calling to operate the service

## Goals

- Support conversational inventory updates and stock questions
- Persist inventory data between sessions
- Implement manual tool-calling agent orchestration in plain Python
- Maintain append-only conversation logs
- Keep the stack simple, transparent, and easy to evaluate

## Non-Goals

- No web frontend is required
- No database is required
- No agent framework is allowed
- No visual dashboard is required

## Chosen Technologies

### Runtime Stack

- Python 3.11+
- FastAPI for the REST API
- Pydantic for schema validation and serialization
- Pydantic Settings for configuration management
- Uvicorn as the ASGI server
- Groq Python SDK for LLM access
- HTTPX for API requests from the agent to the local FastAPI service

### Development Stack

- Pytest for automated testing
- python-dotenv for local environment-variable loading

### CLI and Terminal UX

- Typer for the command-line interface
- Rich for readable terminal output and improved developer experience

## Finalized Python Packages

The expected package set is:

- `fastapi`
- `pydantic`
- `pydantic-settings`
- `uvicorn`
- `groq`
- `httpx`
- `pytest`
- `python-dotenv`
- `typer`
- `rich`

## Why These Packages

### `fastapi`

Used to expose the required inventory endpoints with strong type integration, automatic validation, and straightforward local development.

### `pydantic`

Used for:

- request models
- response models
- inventory record models
- tool argument validation
- structured internal data passing

### `pydantic-settings`

Used for environment-backed application settings, such as:

- Groq API key
- Groq model ID
- FastAPI base URL
- default low-stock threshold
- file paths

### `uvicorn`

Used to run the FastAPI app locally in development and evaluation.

### `groq`

Used as the LLM provider SDK for the agent loop. This project is standardized on Groq rather than OpenAI-hosted inference.

### `httpx`

Used by the agent to call the FastAPI inventory service over HTTP. This keeps the agent/API boundary realistic and easy to test.

### `pytest`

Used to validate the eval requirements, especially:

- endpoint correctness
- CSV persistence
- append-only logging
- multi-step interaction flows

### `python-dotenv`

Used for local `.env` support during development.

### `typer`

Used to build a cleaner CLI for the agent and optionally local utility commands.

### `rich`

Used to improve terminal readability for:

- user prompts
- tool-call messages
- errors
- debug output
- development diagnostics

## Model Hosting and LLM Choice

### Provider

- Groq

### Recommended Model

- `openai/gpt-oss-20b`

### Reason For Selection

This model is the recommended default because it best balances:

- low cost
- high throughput
- enough reasoning quality for tool selection
- enough instruction-following quality for conversational stock updates

The project does not require deep multi-hour reasoning. It requires consistent interpretation of simple business language, reliable tool routing, and stable multi-step interactions. `openai/gpt-oss-20b` is a good fit for that profile.

### Model Fallbacks

- Higher-quality fallback: `openai/gpt-oss-120b`
- Cheapest prototype fallback: `llama-3.1-8b-instant`

### Model Selection Policy

Use `openai/gpt-oss-20b` by default. Only move to a larger model if testing shows repeated failures in:

- tool selection accuracy
- handling ambiguous phrasing
- multi-step conversational follow-up
- clean final-answer generation after tool use

## Architecture

The system should be split into two primary layers.

### 1. Inventory API Layer

Responsibilities:

- load and persist product data in `data/products.csv`
- validate incoming payloads
- expose inventory operations
- return descriptive HTTP errors

Required endpoints:

- `GET /inventory`
- `POST /inventory`
- `PATCH /inventory/{product_id}`
- `GET /inventory/alerts`

### 2. Agent Layer

Responsibilities:

- read user input from the terminal
- maintain in-memory conversation history for the active session
- define API operations as LLM tools
- send tool definitions and conversation state to the LLM
- execute the selected tool
- inject tool results back into the conversation
- repeat until a final non-tool response is returned
- log all activity to `data/conversation_log.csv`

## Expected Project Structure

Recommended structure:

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
|-- README.md
|-- AGENT_CONTEXT.md
|-- SPECS.md
`-- requirements.txt
```

Notes:

- `agent.py` should remain a thin launcher so the project still matches the assignment shape.
- The actual agent implementation should live in the `agent/` package to keep responsibilities separated.
- Persistent CSV files should live under `data/` rather than the repository root.
- Splitting storage, schemas, and service logic is recommended for testability.

## Configuration

Configuration should be centralized in a Pydantic Settings class.

### Required Environment Variables

- `GROQ_API_KEY`

### Recommended Environment Variables

- `GROQ_MODEL`
- `API_BASE_URL`
- `LOW_STOCK_THRESHOLD`
- `PRODUCTS_CSV_PATH`
- `CONVERSATION_LOG_PATH`
- `LOG_LEVEL`

### Recommended Defaults

- `GROQ_MODEL=openai/gpt-oss-20b`
- `API_BASE_URL=http://127.0.0.1:8000`
- `LOW_STOCK_THRESHOLD=10`
- `PRODUCTS_CSV_PATH=data/products.csv`
- `CONVERSATION_LOG_PATH=data/conversation_log.csv`

## Data Specifications

### Product Data

Products must persist to `data/products.csv`.

Minimum product fields:

- `id`
- `name`
- `downtown_quantity`
- `riverside_quantity`
- `unit`

Recommended additional fields:

- `updated_at`

Notes:

- The eval only explicitly requires support for names, quantities, and units.
- This project will track both store quantities on a single row per product.
- The required quantity columns are `downtown_quantity` and `riverside_quantity`.
- This shape makes store-specific and company-wide inventory checks simpler.

### Product Creation Rules

- New product creation must compare against the existing catalog before inserting a record.
- If the product already exists, the API should reject duplicate creation and return a descriptive message indicating the product is already tracked.

### Unit Normalization Policy

- Stored units should use canonical plural forms.
- The agent may accept close natural-language singular or plural phrasing from the user.
- The API should normalize accepted units before persisting them.

### Conversation Log Data

Conversation events must persist to `data/conversation_log.csv`.

Required columns:

- `actor`
- `message`
- `tool_call`
- `timestamp`

Rules:

- append-only
- never overwrite previous sessions
- log every meaningful loop event
- preserve message content verbatim

Recommended logged events:

- user input
- tool selection
- tool result
- final agent response
- recoverable error messages

## API Specifications

### `GET /inventory`

Returns the full product catalog.

Expected behavior:

- status `200`
- returns a list of products

### `POST /inventory`

Creates a new inventory item.

Required request fields:

- `name`
- `quantity`
- `unit`
- `location`

Expected behavior:

- status `201`
- persists to CSV
- returns the created record
- rejects duplicate product creation with a descriptive response

### `PATCH /inventory/{product_id}`

Updates product stock by applying a delta.

Required request field:

- `delta_value`

Required request context:

- the target store location must be known before the API applies the update
- `product_id` identifies the single product row
- `location` determines whether the API updates `downtown_quantity` or `riverside_quantity`

Expected behavior:

- positive values increase stock
- negative values decrease stock
- status `200` on success
- `404` if the product does not exist

### `GET /inventory/alerts`

Returns products whose quantity is below a threshold.

Expected behavior:

- default threshold is `10`
- threshold may be configurable
- status `200`
- should support store-specific alerts
- should support company-wide alerts
- response language should distinguish between local low stock and company-wide low stock

## Agent Specifications

### Agent Loop

The agent loop must be implemented manually in plain Python:

1. Observe
2. Think
3. Act
4. Update
5. Repeat

This must not rely on LangChain, LlamaIndex, AutoGen, or any other agent framework.

### Tool Definitions

Each tool should include:

- `name`
- `description`
- typed `parameters`

Recommended tool set:

- `list_inventory`
- `add_product`
- `update_stock`
- `get_low_stock_alerts`

### Tool Execution Strategy

- Convert each tool definition into the structure expected by the Groq SDK
- Validate tool arguments before making the API call
- Call the local FastAPI endpoint with HTTPX
- Normalize the tool result into a compact message for reinjection into the conversation
- Ask a follow-up question when a stock-changing user request does not specify the store

### Conversation History

Conversation history should remain in memory for the full interactive session.

Recommended stored message types:

- system
- user
- assistant
- tool

### CLI Requirements

The terminal interface should:

- accept ongoing user input
- print final agent responses
- handle exit commands cleanly
- remain usable without any browser or GUI

Typer should be used to provide a clean command entry point. Rich should be used to keep the console output readable.

## Error Handling

The implementation should handle:

- invalid tool arguments
- invalid inventory input
- missing products
- malformed CSV rows
- unavailable API server
- LLM request failure
- empty or malformed tool calls

Recommended behavior:

- return descriptive API errors
- avoid crashing the interactive loop for recoverable failures
- log errors that affect the conversation flow

## Testing Requirements

The project should include tests that cover the visible eval criteria.

Minimum recommended test coverage:

- API returns correct responses for all four endpoints
- product creation persists across reload/restart conditions
- low-stock alerts respect the default threshold
- stock updates apply positive and negative deltas correctly
- `conversation_log.csv` is created when needed
- log rows contain all required columns
- logging appends rather than overwrites

Recommended additional testing:

- agent tool argument normalization
- multi-step interaction simulation
- missing-product error paths

## Implementation Constraints

- Use CSV persistence, not a database
- Keep the implementation understandable by another engineer quickly
- Favor explicit code over abstraction-heavy code
- Keep tool calling deterministic where possible
- Avoid unnecessary dependencies

## Delivery Expectations

The final implementation should be easy to run locally and should document:

- how to install dependencies
- how to set environment variables
- how to start the FastAPI server
- how to run the agent CLI
- any sample prompts for testing the workflow

## Suggested Implementation Order

1. Build and test CSV-backed storage utilities
2. Build Pydantic schemas
3. Implement the FastAPI endpoints
4. Add API tests
5. Build configuration management with Pydantic Settings
6. Implement the CSV conversation logger
7. Implement Groq-backed tool definitions and the manual agent loop
8. Add Typer CLI and Rich terminal formatting
9. Validate one or more multi-step flows end to end
10. Update the README with run instructions

## Reference Summary

This specification reflects the currently agreed project decisions:

- Pydantic is required
- Groq is the LLM host
- `openai/gpt-oss-20b` is the default model
- FastAPI plus CSV persistence is the backend approach
- The agent loop is hand-coded in Python
- Typer and Rich are included
- Pytest and dotenv support are included for development
