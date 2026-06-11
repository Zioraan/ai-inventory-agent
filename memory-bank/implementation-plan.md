# Implementation Plan

## Phase 1 — Configuration Foundation

- [x] Create `config/settings.py` with Pydantic Settings and `.env` loading

## Phase 2 — CSV Storage Layer

- [x] Implement `api/storage.py` with load, save, and conversation log helpers
- [x] Add `tests/test_storage.py`

## Phase 3 — Schemas and Business Logic

- [x] Build `api/schemas.py`
- [x] Build `api/services.py` with unit/location normalization, duplicate detection, clamp-at-zero

## Phase 4 — FastAPI Endpoints

- [x] Wire `api/routes.py` and `api/app.py` for all four endpoints
- [x] Add `tests/test_api.py`

## Phase 5 — Conversation Logger

- [x] Implement `agent/logger.py`
- [x] Add `tests/test_logging.py`

## Phase 6 — Agent Tools and HTTP Client

- [x] Implement `agent/tools.py` with HTTPX tool execution
- [x] Implement `agent/client.py`

## Phase 7 — Manual Agent Loop

- [x] Build `agent/loop.py` with Observe → Think → Act → Update → Repeat
- [x] Add `tests/test_agent_loop.py`

## Phase 8 — CLI and Entry Point

- [x] Build `agent/cli.py` and thin `agent.py` entry point

## Phase 9 — Cleanup and Documentation

- [x] Remove 4Geeks boilerplate (`main.py`, `server.py`, `learn.json`)
- [x] Create memory-bank documentation
- [x] Update README with run instructions

## Verification Checklist

- [x] `pytest` passes all four test modules
- [x] All four endpoints match SCHEMA.md response shapes
- [x] Product changes persist after service reload
- [x] Conversation log is append-only with required columns
- [ ] Manual end-to-end check with live Groq API key (requires user `.env` setup)
