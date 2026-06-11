# AI Inventory Agent

A conversational inventory system for a small coffee business with two locations: Downtown and Riverside.

Staff can report stock changes and ask inventory questions in natural language. The system has two runtime parts:

1. A FastAPI inventory API backed by CSV persistence
2. A Groq-backed Python agent that uses hand-coded tool calling against that API

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example env file and add your Groq API key:

```bash
cp .env.example .env
```

Required variable:

- `GROQ_API_KEY` — your Groq API key

Optional variables (defaults are provided):

- `GROQ_MODEL=openai/gpt-oss-20b`
- `API_BASE_URL=http://127.0.0.1:8000`
- `LOW_STOCK_THRESHOLD=10`
- `PRODUCTS_CSV_PATH=data/products.csv`
- `CONVERSATION_LOG_PATH=data/conversation_log.csv`

### 3. Start The API

```bash
uvicorn api.app:app --reload
```

The API runs at `http://127.0.0.1:8000`. Swagger docs are available at `http://127.0.0.1:8000/docs`.

### 4. Start The Agent

In a second terminal:

```bash
python agent.py
```

Type `exit` or `quit` to leave the conversation.

## Sample Prompts

- "We just received 12 cartons of oat milk at Downtown."
- "We sold 4 croissants at Riverside."
- "What is running low at Downtown?"
- "What products are low across the company?"

If you omit the store on a stock change, the agent should ask which location is affected.

## Run Tests

```bash
pytest
```

## Repository Layout

```text
ai-inventory-agent/
|-- agent.py              # Thin CLI launcher
|-- api/                  # FastAPI service
|-- agent/                # Groq agent loop, tools, logging
|-- config/               # Pydantic settings
|-- data/
|   |-- products.csv      # Inventory source of truth
|   `-- conversation_log.csv
|-- tests/
|-- memory-bank/          # Project documentation
|-- AGENT_CONTEXT.md
|-- SCHEMA.md
`-- SPECS.md
```

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/inventory` | List all products |
| POST | `/inventory` | Create a product |
| PATCH | `/inventory/{product_id}` | Apply a stock delta at one store |
| GET | `/inventory/alerts` | Store-specific or company-wide low-stock alerts |

## Design Notes

- Only the API reads and writes `data/products.csv`
- The agent calls the API over HTTPX; it never touches inventory CSV directly
- Stock updates clamp to zero when a delta would drive quantity negative
- Duplicate product names are rejected with HTTP 409
- Conversation logs are append-only in `data/conversation_log.csv`

## Further Reading

- [SPECS.md](SPECS.md) — technical build specification
- [SCHEMA.md](SCHEMA.md) — API and tool argument contracts
- [AGENT_CONTEXT.md](AGENT_CONTEXT.md) — project background and evaluation criteria
