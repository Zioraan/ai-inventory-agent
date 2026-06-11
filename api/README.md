# API Directory

This directory should contain the FastAPI inventory service implementation.

Recommended contents:

- `app.py`
  - FastAPI application setup and route registration
- `routes.py`
  - HTTP endpoint handlers
- `schemas.py`
  - Pydantic request and response models
- `services.py`
  - Inventory business logic
- `storage.py`
  - CSV persistence helpers for inventory data

Guideline:

- Keep HTTP concerns separate from CSV persistence and business rules.
