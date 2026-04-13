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
