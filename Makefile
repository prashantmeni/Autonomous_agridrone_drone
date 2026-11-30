.DEFAULT_GOAL := help

PYTHON ?= python3

.PHONY: help install test test-all lint format typecheck run sim dashboard docker clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

install: ## Install the package with development dependencies
	$(PYTHON) -m pip install -e ".[dev]"

test: ## Run the unit and integration tests (what CI runs)
	$(PYTHON) -m pytest tests/unit tests/integration -q

test-all: ## Run the full suite; hardware/simulation tests skip without hardware
	$(PYTHON) -m pytest -q

lint: ## Lint the Python sources with Ruff
	$(PYTHON) -m ruff check src tests

format: ## Format the Python sources with Ruff
	$(PYTHON) -m ruff format src tests

typecheck: ## Type-check the package with mypy
	$(PYTHON) -m mypy src

run: ## Run against the development config
	$(PYTHON) -m drone.main --config config/development.yaml

sim: ## Run against the SITL simulation config
	$(PYTHON) -m drone.main --config config/simulation.yaml

dashboard: ## Install and build the React dashboard
	cd dashboard && npm ci && npm run build

docker: ## Build the container image
	docker build -t agridrone:latest .

clean: ## Remove caches and build artifacts
	rm -rf .pytest_cache .ruff_cache .mypy_cache build dist *.egg-info
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
