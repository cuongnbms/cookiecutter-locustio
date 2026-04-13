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
