# List all commands
default:
    @just --list

# Do a dev install
setup:
    uv sync --all-extras --dev

# Run Plotly Dash app
run:
    uv run src/topology_gui/_internal/app.py

# Auto-fix code issues
fix:
    uv run ruff format .
    uv run ruff check --fix .

# Build a release
build:
    uv build