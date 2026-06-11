# About The Project

## Purpose

Build a conversational inventory agent for a small local coffee shop supply business with two physical locations: Downtown and Riverside.

Staff can report stock changes and ask inventory questions in natural language instead of filling out forms.

## Runtime Components

1. **FastAPI inventory API** — manages `data/products.csv` as the single source of truth
2. **Groq-backed Python agent** — hand-coded tool-calling loop that talks to the API over HTTP

## Key Behaviors

- Stock updates require a store location; the agent asks when it is missing
- Duplicate product creation is rejected by the API
- Low-stock alerts support store-specific and company-wide scopes
- Stock quantities clamp to zero when an update would go negative
- Conversation events append to `data/conversation_log.csv`

## Documentation

- [SPECS.md](../SPECS.md) — technical specification
- [SCHEMA.md](../SCHEMA.md) — API and tool contracts
- [AGENT_CONTEXT.md](../AGENT_CONTEXT.md) — evaluation criteria and stakeholder context
