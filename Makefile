# Svarog Makefile — uv-based Python project management

.PHONY: help install install-dev test lint typecheck clean format run start

help:
	@echo "Svarog Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  install       Install production dependencies with uv"
	@echo "  install-dev   Install dev dependencies with uv"
	@echo "  test          Run tests with pytest"
	@echo "  lint          Run flake8 linter"
	@echo "  typecheck     Run mypy type checker"
	@echo "  format        Format code with ruff (requires ruff installed)"
	@echo "  run           Run Svarog service with --request"
	@echo "  start         Start interactive mode"
	@echo "  clean         Remove build artifacts and cache"

install:
	uv pip sync requirements.txt

install-dev: install
	uv pip sync requirements-dev.txt

test:
	pytest tests/ -v

lint:
	flake8 src/ tests/

typecheck:
	mypy src/ tests/

format:
	ruff format src/ tests/
	ruff check --fix src/ tests/

run:
	python main.py $(if $(request),--request "$(request)","--help")

start:
	python main.py --interactive

clean:
	rm -rf .venv __pycache__ .mypy_cache .pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
