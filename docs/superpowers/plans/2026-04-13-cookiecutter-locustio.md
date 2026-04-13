# Cookiecutter Locust.io Template Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a cookiecutter template that generates task-based modular Locust load test + functional test projects for REST APIs.

**Architecture:** Cookiecutter template with Jinja2 templating. The generated project uses a task-based modular pattern where plain functions in `tasks/` are composed into load and functional scenarios. Config is loaded from per-environment `.env` files with host env var overrides.

**Tech Stack:** Cookiecutter, Locust, python-dotenv, uv, ruff

---

## File Map

All files live under the repo root `/Users/cuongnb/Workspace/utils/cookiecutter-locustio/`.

**Cookiecutter scaffolding (repo root):**
- `cookiecutter.json` — template variables
- `hooks/post_gen_project.py` — post-generation hook (init git, uv sync)

**Generated project template (`{{cookiecutter.project_slug}}/`):**
- `lib/__init__.py` — empty
- `lib/config.py` — config loader
- `tasks/__init__.py` — empty
- `tasks/example_task.py` — example API operations
- `scenarios/__init__.py` — empty
- `scenarios/load.py` — load test scenario
- `scenarios/functional.py` — functional test scenario
- `envs/.env.dev` — dev environment defaults
- `envs/.env.staging` — staging environment defaults
- `envs/.env.prod` — prod environment defaults
- `pyproject.toml` — project config + dependencies
- `Makefile` — common commands
- `.gitignore` — ignore patterns
- `README.md` — generated project documentation

---

### Task 1: Cookiecutter JSON Config

**Files:**
- Create: `cookiecutter.json`

- [ ] **Step 1: Create `cookiecutter.json`**

```json
{
  "project_name": "My Service Load Test",
  "project_slug": "{{ cookiecutter.project_name.lower().replace(' ', '-') }}",
  "target_host": "http://localhost:8080",
  "author": "Your Name",
  "description": "Load and functional tests for My Service"
}
```

- [ ] **Step 2: Verify JSON is valid**

Run: `python3 -c "import json; json.load(open('cookiecutter.json')); print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add cookiecutter.json
git commit -m "feat: add cookiecutter.json with template variables"
```

---

### Task 2: Config Loader (`lib/config.py`)

**Files:**
- Create: `{{cookiecutter.project_slug}}/lib/__init__.py`
- Create: `{{cookiecutter.project_slug}}/lib/config.py`

- [ ] **Step 1: Create empty `__init__.py`**

Create `{{cookiecutter.project_slug}}/lib/__init__.py` as an empty file.

- [ ] **Step 2: Create `config.py`**

```python
import os
from pathlib import Path

from dotenv import load_dotenv


def load_config(env: str = None):
    """Load config from .env file + host environment variables."""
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

- [ ] **Step 3: Commit**

```bash
git add "{{cookiecutter.project_slug}}/lib/"
git commit -m "feat: add config loader with env file + env var support"
```

---

### Task 3: Environment Files

**Files:**
- Create: `{{cookiecutter.project_slug}}/envs/.env.dev`
- Create: `{{cookiecutter.project_slug}}/envs/.env.staging`
- Create: `{{cookiecutter.project_slug}}/envs/.env.prod`

- [ ] **Step 1: Create `.env.dev`**

```
TARGET_HOST={{ cookiecutter.target_host }}
AUTH_TOKEN=dev-token-here
```

- [ ] **Step 2: Create `.env.staging`**

```
TARGET_HOST=https://staging.example.com
AUTH_TOKEN=staging-token-here
```

- [ ] **Step 3: Create `.env.prod`**

```
TARGET_HOST=https://api.example.com
AUTH_TOKEN=prod-token-here
```

- [ ] **Step 4: Commit**

```bash
git add "{{cookiecutter.project_slug}}/envs/"
git commit -m "feat: add per-environment .env files (dev, staging, prod)"
```

---

### Task 4: Example Task Module

**Files:**
- Create: `{{cookiecutter.project_slug}}/tasks/__init__.py`
- Create: `{{cookiecutter.project_slug}}/tasks/example_task.py`

- [ ] **Step 1: Create empty `__init__.py`**

Create `{{cookiecutter.project_slug}}/tasks/__init__.py` as an empty file.

- [ ] **Step 2: Create `example_task.py`**

```python
from lib.config import settings


def create_item(client):
    """Create an item and return response."""
    payload = {"name": "test-item", "description": "created by load test"}
    response = client.post(
        "/api/items",
        json=payload,
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response


def get_item(client, item_id):
    """Get an item by ID."""
    response = client.get(
        f"/api/items/{item_id}",
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response


def delete_item(client, item_id):
    """Delete an item by ID."""
    response = client.delete(
        f"/api/items/{item_id}",
        headers={"Authorization": f"Bearer {settings.token}"},
    )
    return response
```

- [ ] **Step 3: Commit**

```bash
git add "{{cookiecutter.project_slug}}/tasks/"
git commit -m "feat: add example task module with CRUD operations"
```

---

### Task 5: Load Test Scenario

**Files:**
- Create: `{{cookiecutter.project_slug}}/scenarios/__init__.py`
- Create: `{{cookiecutter.project_slug}}/scenarios/load.py`

- [ ] **Step 1: Create empty `__init__.py`**

Create `{{cookiecutter.project_slug}}/scenarios/__init__.py` as an empty file.

- [ ] **Step 2: Create `load.py`**

```python
from locust import HttpUser, between, task

from tasks.example_task import create_item, delete_item, get_item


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

- [ ] **Step 3: Commit**

```bash
git add "{{cookiecutter.project_slug}}/scenarios/"
git commit -m "feat: add load test scenario with weighted task composition"
```

---

### Task 6: Functional Test Scenario

**Files:**
- Create: `{{cookiecutter.project_slug}}/scenarios/functional.py`

- [ ] **Step 1: Create `functional.py`**

```python
from locust import HttpUser, between, task

from tasks.example_task import create_item, delete_item, get_item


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

        # Done — stop after one run
        self.environment.runner.quit()
```

- [ ] **Step 2: Commit**

```bash
git add "{{cookiecutter.project_slug}}/scenarios/functional.py"
git commit -m "feat: add functional test scenario with sequential assertions"
```

---

### Task 7: Project Config (`pyproject.toml`)

**Files:**
- Create: `{{cookiecutter.project_slug}}/pyproject.toml`

- [ ] **Step 1: Create `pyproject.toml`**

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

- [ ] **Step 2: Commit**

```bash
git add "{{cookiecutter.project_slug}}/pyproject.toml"
git commit -m "feat: add pyproject.toml with locust and dotenv dependencies"
```

---

### Task 8: Makefile

**Files:**
- Create: `{{cookiecutter.project_slug}}/Makefile`

- [ ] **Step 1: Create `Makefile`**

Note: Makefile requires real tabs for indentation, not spaces.

```makefile
.PHONY: load functional fmt lint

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

- [ ] **Step 2: Commit**

```bash
git add "{{cookiecutter.project_slug}}/Makefile"
git commit -m "feat: add Makefile with load, functional, fmt, lint targets"
```

---

### Task 9: .gitignore

**Files:**
- Create: `{{cookiecutter.project_slug}}/.gitignore`

- [ ] **Step 1: Create `.gitignore`**

```
# Secrets (root-level .env only — envs/.env.* are tracked)
.env

# Python
__pycache__/
*.pyc
*.pyo

# Virtual environment
.venv/

# uv
uv.lock

# IDE
.idea/
.vscode/
*.swp
```

- [ ] **Step 2: Commit**

```bash
git add "{{cookiecutter.project_slug}}/.gitignore"
git commit -m "feat: add .gitignore for generated projects"
```

---

### Task 10: README.md

**Files:**
- Create: `{{cookiecutter.project_slug}}/README.md`

- [ ] **Step 1: Create `README.md`**

```markdown
# {{ cookiecutter.project_name }}

{{ cookiecutter.description }}

## Setup

```bash
uv sync
uv sync --group dev  # for ruff
```

## Usage

### Load Test

Run with Locust web UI:

```bash
make load
```

Or headless:

```bash
uv run locust -f scenarios/load.py --host=http://localhost:8080 --headless -u 10 -r 2 --run-time 60s
```

### Functional Test

Run sequential API flow with assertions (single user, headless):

```bash
make functional
```

### Switch Environment

```bash
ENV=staging make functional
ENV=prod make load
```

Override specific values via host env vars:

```bash
AUTH_TOKEN=my-secret-token make functional
```

## Project Structure

- `tasks/` — Reusable API operations (one file per domain). Plain functions that take a Locust client and return the response.
- `scenarios/` — Locust test scenarios that compose tasks.
  - `load.py` — Load test with weighted tasks and wait times.
  - `functional.py` — Sequential functional test with assertions.
- `lib/` — Shared utilities (config loader).
- `envs/` — Per-environment `.env` files (non-secret defaults).

## Adding New Tasks

1. Create a new file in `tasks/` (e.g., `tasks/user_task.py`)
2. Write plain functions that use `client` to make requests
3. Import and compose them in `scenarios/load.py` or `scenarios/functional.py`
```

- [ ] **Step 2: Commit**

```bash
git add "{{cookiecutter.project_slug}}/README.md"
git commit -m "feat: add README with setup, usage, and project structure docs"
```

---

### Task 11: Post-Generation Hook

**Files:**
- Create: `hooks/post_gen_project.py`

- [ ] **Step 1: Create `hooks/post_gen_project.py`**

This hook runs after cookiecutter generates the project. It initializes a git repo and runs `uv sync`.

```python
import subprocess
import sys


def run(cmd):
    """Run a shell command, print output, and exit on failure."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print(f"Warning: '{cmd}' failed: {result.stderr}", file=sys.stderr)


def main():
    run("git init")
    run("git add .")
    run('git commit -m "Initial commit from cookiecutter-locustio"')
    run("uv sync")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Commit**

```bash
git add hooks/
git commit -m "feat: add post-generation hook (git init + uv sync)"
```

---

### Task 12: End-to-End Validation

- [ ] **Step 1: Generate a test project from the template**

Run from a temporary directory:

```bash
cd /tmp
cookiecutter /Users/cuongnb/Workspace/utils/cookiecutter-locustio --no-input
```

Expected: A directory `my-service-load-test/` is created with all files.

- [ ] **Step 2: Verify generated file structure**

```bash
find /tmp/my-service-load-test -type f | sort
```

Expected output:
```
/tmp/my-service-load-test/.gitignore
/tmp/my-service-load-test/Makefile
/tmp/my-service-load-test/README.md
/tmp/my-service-load-test/envs/.env.dev
/tmp/my-service-load-test/envs/.env.staging
/tmp/my-service-load-test/envs/.env.prod
/tmp/my-service-load-test/lib/__init__.py
/tmp/my-service-load-test/lib/config.py
/tmp/my-service-load-test/pyproject.toml
/tmp/my-service-load-test/scenarios/__init__.py
/tmp/my-service-load-test/scenarios/functional.py
/tmp/my-service-load-test/scenarios/load.py
/tmp/my-service-load-test/tasks/__init__.py
/tmp/my-service-load-test/tasks/example_task.py
```

- [ ] **Step 3: Verify Python syntax is valid in generated files**

```bash
cd /tmp/my-service-load-test
python3 -c "import py_compile; py_compile.compile('lib/config.py', doraise=True); print('config.py OK')"
python3 -c "import py_compile; py_compile.compile('tasks/example_task.py', doraise=True); print('example_task.py OK')"
python3 -c "import py_compile; py_compile.compile('scenarios/load.py', doraise=True); print('load.py OK')"
python3 -c "import py_compile; py_compile.compile('scenarios/functional.py', doraise=True); print('functional.py OK')"
```

Expected: All files report OK.

- [ ] **Step 4: Verify uv can resolve dependencies**

```bash
cd /tmp/my-service-load-test
uv sync
```

Expected: Dependencies install without errors.

- [ ] **Step 5: Verify Locust can discover the scenarios**

```bash
cd /tmp/my-service-load-test
uv run locust -f scenarios/load.py --list
uv run locust -f scenarios/functional.py --list
```

Expected: `LoadTestUser` and `FunctionalTestUser` are listed respectively.

- [ ] **Step 6: Clean up test project**

```bash
rm -rf /tmp/my-service-load-test
```

- [ ] **Step 7: Commit plan as done**

```bash
cd /Users/cuongnb/Workspace/utils/cookiecutter-locustio
git add docs/superpowers/plans/
git commit -m "docs: add implementation plan"
```
