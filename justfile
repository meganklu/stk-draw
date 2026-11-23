# List all commands
default:
    @just --list

# Do a dev install
setup:
    uv sync --all-extras --dev

# Update the requirements.txt file for Plotly Cloud deployment
requirements:
    uv export --no-dev --no-hashes --no-emit-project -o src/stk_draw/requirements.txt

# Run Plotly Dash app
run:
    uv run src/stk_draw/app.py

# Auto-fix code issues
fix:
    uv run ruff format .
    uv run ruff check --fix .

# Build a release
build:
    uv build
