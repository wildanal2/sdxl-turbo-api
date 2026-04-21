.PHONY: dev install setup clean run

# Default target
all: help

## setup — Create virtual environment and install dependencies
setup:
	@echo "Creating virtual environment with uv..."
	@uv venv --python python3
	@echo "Installing dependencies..."
	@uv pip install -r requirements.txt

## install — Install dependencies using uv
install:
	@uv pip install -r requirements.txt

## dev — Run development server with hot reload
dev:
	@echo "Starting SDXL Turbo API..."
	@uv run python main.py

## run — Run the API server
run:
	@uv run python main.py

## clean — Remove virtual environment and cache files
clean:
	@echo "Cleaning up..."
	@rm -rf .venv
	@rm -rf __pycache__
	@rm -rf .pytest_cache
	@rm -rf *.pyc
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true

## help — Show this help message
help:
	@echo "SDXL Turbo API - Available commands:"
	@echo ""
	@echo "  make setup    — Create venv and install dependencies"
	@echo "  make install  — Install dependencies"
	@echo "  make dev      — Run development server"
	@echo "  make run      — Run production server"
	@echo "  make clean    — Remove venv and cache files"
	@echo ""