.PHONY: sync lint format test check train

sync:
	uv sync --group dev

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest -q

check: lint test

train:
	uv run python scripts/train.py --config configs/baseline.yaml
