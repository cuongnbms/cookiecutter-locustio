# Cookiecutter Locust.io Load Test & Functional Test Template

## Overview

A cookiecutter template for generating load test + functional test projects targeting REST APIs. Designed as an internal team template — teams generate a new project per service/API.

**Key decisions:**
- Task-based modular structure (one file per API operation)
- Locust in single-user headless mode for functional tests (no pytest)
- uv for dependency management
- `.env` files per environment + host env var overrides
- Bearer token authentication

## Cookiecutter Variables

```json
{
  "project_name": "My Service Load Test",
  "project_slug": "{{ cookiecutter.project_name.lower().replace(' ', '-') }}",
  "target_host": "http://localhost:8080",
  "author": "Your Name",
  "description": "Load and functional tests for My Service"
}
```

## Generated Project Structure

```
{{cookiecutter.project_slug}}/
├── tasks/
│   ├── __init__.py
│   └── example_task.py             # Example: create + get + delete operations
├── scenarios/
│   ├── __init__.py
│   ├── load.py                     # Load test scenario (composes tasks)
│   └── functional.py              # Functional test (single-user, sequential)
├── lib/
│   ├── __init__.py
│   └── config.py                   # Config loader: .env files + env vars
├── envs/
│   ├── .env.dev
│   ├── .env.staging
│   └── .env.prod
├── pyproject.toml
├── Makefile
├── .gitignore
└── README.md
```

## Task Module Pattern

Each file in `tasks/` contains plain functions representing one API operation. Tasks take a Locust `HttpUser` client, make the request, and return the response. No decorators, no assertions — pure reusable request logic.

```python
from lib.config import settings

def create_item(client):
    payload = {"name": "test-item", "description": "created by load test"}
    response = client.post(
        "/api/items",
        json=payload,
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response

def get_item(client, item_id):
    response = client.get(
        f"/api/items/{item_id}",
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response

def delete_item(client, item_id):
    response = client.delete(
        f"/api/items/{item_id}",
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response
```

## Scenarios

### Load Test (`scenarios/load.py`)

Composes tasks into weighted Locust behaviors. Multiple tasks run concurrently with random wait times.

```python
from locust import HttpUser, task, between
from tasks.example_task import create_item, get_item, delete_item

class LoadTestUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def create_and_get_flow(self):
        resp = create_item(self.client)
        if resp.status_code == 201:
            item_id = resp.json()["id"]
            get_item(self.client, item_id)

    @task(1)
    def full_lifecycle(self):
        resp = create_item(self.client)
        if resp.status_code == 201:
            item_id = resp.json()["id"]
            get_item(self.client, item_id)
            delete_item(self.client, item_id)
```

### Functional Test (`scenarios/functional.py`)

Sequential multi-step flow. Runs with 1 user, asserts on every response, quits after one pass.

```python
from locust import HttpUser, task, between
from tasks.example_task import create_item, get_item, delete_item

class FunctionalTestUser(HttpUser):
    wait_time = between(0, 0)

    @task
    def test_item_lifecycle(self):
        # Step 1: Create
        resp = create_item(self.client)
        assert resp.status_code == 201, f"Create failed: {resp.status_code}"
        item_id = resp.json()["id"]

        # Step 2: Get and verify
        resp = get_item(self.client, item_id)
        assert resp.status_code == 200, f"Get failed: {resp.status_code}"
        assert resp.json()["name"] == "test-item"

        # Step 3: Delete and verify
        resp = delete_item(self.client, item_id)
        assert resp.status_code == 204, f"Delete failed: {resp.status_code}"

        # Done
        self.environment.runner.quit()
```

## Config & Environment Management

### Config Loader (`lib/config.py`)

Loads settings from `.env` files with host env var override. The `ENV` variable selects which `.env.{env}` file to load (defaults to `dev`). Host environment variables always take precedence over file values.

```python
import os
from pathlib import Path
from dotenv import load_dotenv

def load_config(env: str = None):
    env = env or os.getenv("ENV", "dev")
    env_file = Path(__file__).parent.parent / "envs" / f".env.{env}"
    if env_file.exists():
        load_dotenv(env_file, override=False)
    return Settings()

class Settings:
    @property
    def host(self):
        return os.getenv("TARGET_HOST", "{{ cookiecutter.target_host }}")

    @property
    def token(self):
        return os.getenv("AUTH_TOKEN", "")

settings = load_config()
```

### Environment Files

`envs/.env.dev`, `.env.staging`, `.env.prod` are tracked in git — they contain per-environment defaults (hostnames, non-secret config). Actual secrets (`AUTH_TOKEN`) should be set via host env vars or CI variables.

```
TARGET_HOST=http://localhost:8080
AUTH_TOKEN=dev-token-here
```

## Makefile

```makefile
load:
	uv run locust -f scenarios/load.py --host=$(TARGET_HOST)

functional:
	uv run locust -f scenarios/functional.py --host=$(TARGET_HOST) \
		--headless -u 1 -r 1 --run-time 30s

fmt:
	uv run ruff format .

lint:
	uv run ruff check .
```

## Dependencies (`pyproject.toml`)

```toml
[project]
name = "{{ cookiecutter.project_slug }}"
version = "0.1.0"
description = "{{ cookiecutter.description }}"
requires-python = ">=3.11"
dependencies = [
    "locust>=2.20",
    "python-dotenv>=1.0",
]

[project.optional-dependencies]
dev = [
    "ruff>=0.4",
]
```

## .gitignore

- `.env` (root-level secrets)
- `__pycache__/`
- `.venv/`
- `*.pyc`

Note: `envs/.env.*` files are tracked (non-secret defaults).
