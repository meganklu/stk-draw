# List all commands
default:
    @just --list

# Do a dev install
setup:
    uv sync --all-extras --dev