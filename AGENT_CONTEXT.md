# Inventory Agent Project Context

## Purpose

Build an inventory agent for a small local coffee shop supply business with two physical locations.

The business problem is not low sales. The problem is poor visibility into current stock. The team cannot reliably answer operational questions such as:

- Do we have enough of this product to cover the week?
- What products are running low?
- What changed in stock today?

The owner, Carla, does not want a dashboard that staff must maintain manually. She wants a system that can be used conversationally in natural language and that can both answer questions and perform stock updates.

## Product Goal

The system should let a user interact in standard language instead of forms. Example intents include:

- "We just received 30 units of oat milk."
- "We sold 12 bags of arabica today."
- "What products are running low?"

The experience should feel like a conversation, not a form.

## Required Deliverables

The project has two parts that must work together:

1. A REST API built with FastAPI that manages inventory data.
2. An AI agent written in Python that uses an LLM and calls the API endpoints as tools in a loop.

## API Requirements

Primary implementation target:

- `api/app.py`

Responsibilities:

- Store inventory data in `data/products.csv` so data persists between sessions.
- Manage product listing, creation, stock updates, and low-stock lookups.

Boundary rule:

- The API must be the only component that reads from or writes to the inventory CSV.
- The agent should interact only with the API, not the CSV directly.

Required endpoints:

- `GET /inventory`
  - Returns the full product list.
- `POST /inventory`
  - Adds a new product.
  - Expected product fields: `name`, `quantity`, `unit`, `location`.
  - Must compare against the existing catalog and inform the user if the product already exists.
- `PATCH /inventory/{product_id}`
  - Updates stock for an existing product.
  - Must accept a `delta_value`.
  - The target store location must be known before applying the update.
  - `product_id` refers to the single product row, and `location` determines whether the API updates `downtown_quantity` or `riverside_quantity`.
  - Positive values represent incoming stock.
  - Negative values represent outgoing stock.
- `GET /inventory/alerts`
  - Returns all products whose quantity is below a configurable threshold.
  - Default threshold: `10` units.
  - Should support both store-specific alerts and company-wide alerts with different wording.

API behavior requirements:

- Return appropriate HTTP status codes.
- Return descriptive error messages when requests fail.

## Agent Requirements

Primary implementation target:

- `agent.py`

Architecture note:

- `agent.py` should remain a thin entry point.
- The actual loop, CLI, Groq client setup, tool definitions, and logging logic should live in an `agent/` package.

Responsibilities:

- Define the API endpoints as tools for the LLM.
- Each tool must have:
  - A clear `name`
  - A clear `description`
  - Typed `parameters`
- Implement the full agent loop manually in plain Python.
- Maintain in-memory conversation history for the full session.
- Expose a simple CLI interface that reads user input from the terminal and prints the agent response.
- Ask a follow-up question when a stock-changing request does not specify which store is affected.

Required loop:

1. Observe: read user input
2. Think: send the input plus tool definitions to the LLM
3. Act: call the tool selected by the LLM
4. Update: inject the tool result back into the LLM context
5. Repeat until the LLM returns a final response with no pending tool calls

Additional agent constraints:

- Do not use an agent framework such as LangChain, LlamaIndex, AutoGen, or similar.
- The loop must be implemented manually in plain Python.
- The loop should terminate cleanly when the LLM returns a final response.

## Conversation Logging Requirements

Every event in the loop must be appended to `data/conversation_log.csv`.

This file is append-only:

- Do not overwrite prior sessions.
- Persist rows across sessions.

Required CSV fields:

- `actor`
  - One of: `user`, `agent`, or `tool`
- `message`
  - Text or result content for the event
- `tool_call`
  - Name of the tool called, or empty if not applicable
- `timestamp`
  - ISO 8601 datetime of the event

Logging policy:

- Log message content verbatim.

Examples of events that must be logged:

- User message
- Tool call
- Tool result
- Final agent response

## Domain Notes

The product catalog and data structure have creative freedom as long as the system supports at least:

- Product names
- Quantities
- Units of measure

Project decision for CSV shape:

- Use one row per product in `data/products.csv`.
- Track store quantities in separate columns:
  - `downtown_quantity`
  - `riverside_quantity`
- Keep a single canonical `unit` per product row.

Example units mentioned in the brief:

- `units`
- `kg`
- `liters`

Project decision for unit normalization:

- The API should persist units in canonical plural forms.
- The agent may interpret close natural-language variants from users, but stored values should remain normalized.

The end result should be practical enough that Carla could use it on a normal Monday morning.

## Stakeholder Voice

The following user need was provided in the brief and should shape both API behavior and agent UX:

> "I need to be able to tell the system things like 'we just received 30 units of oat milk' or 'we sold 12 bags of arabica today.' It should understand me and update the stock. I also want to ask things like 'what products are running low?' and get a direct answer. Everything should feel like a conversation, not a form."

## Evaluation Criteria

The provided eval screenshot indicates the implementation will be evaluated on the following points:

- The FastAPI API exposes all four required endpoints and they return correct responses.
- Products are persisted in `products.csv` and survive a server restart.
- The agent loop correctly implements the Observe -> Think -> Act -> Update -> Repeat cycle.
- Tools are defined with names, descriptions, and typed parameters that the LLM can reliably use.
- The agent calls the correct API endpoint when the LLM selects a tool.
- The LLM result is injected back into the conversation history before the next iteration.
- `conversation_log.csv` is created and populated with all four required fields on every event.
- The log is append-only across multiple sessions.
- The agent handles at least one multi-step interaction, for example adding a product and then immediately asking for alerts.
- No agent framework is used; the loop is hand-coded in Python.

Eval note:

- UI design and visual presentation are not evaluated.
- A terminal interface is sufficient.

## Proposed Maintainable Structure

The implementation should prefer a light modular structure instead of placing all logic in one or two files:

- `api/`
  - FastAPI app setup, routes, schemas, business logic, and CSV storage
- `agent/`
  - CLI, loop orchestration, Groq client setup, tool definitions, and conversation logging
- `config/`
  - Pydantic Settings configuration
- `data/`
  - Persistent CSV files such as `products.csv` and `conversation_log.csv`
- `tests/`
  - API, storage, logging, and agent-loop tests

The root `agent.py` file should remain as a thin launcher to preserve compatibility with the assignment shape while keeping the implementation maintainable.

## Remaining Unknowns

No additional hidden eval details are currently documented in this file beyond the screenshots provided. If there are specific seed data expectations, required example prompts, package constraints, or exact test harness assumptions, they should be added before implementation begins.
