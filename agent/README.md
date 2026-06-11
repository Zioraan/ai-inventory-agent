# Agent Directory

This directory should contain the manual LLM agent implementation.

Recommended contents:

- `cli.py`
  - Typer-based terminal entry points
- `client.py`
  - Groq client setup and model configuration
- `tools.py`
  - Tool definitions exposed to the LLM
- `loop.py`
  - Observe -> Think -> Act -> Update -> Repeat loop
- `logger.py`
  - Append-only conversation log writer

Guideline:

- Keep the root `agent.py` thin and place the real agent logic here.
