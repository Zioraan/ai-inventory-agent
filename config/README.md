# Config Directory

This directory should contain centralized application configuration.

Recommended contents:

- `settings.py`
  - Pydantic Settings model
  - Environment variable handling
  - Default file paths and runtime configuration

Guideline:

- Avoid hardcoding model names, API URLs, or CSV paths in feature code.
