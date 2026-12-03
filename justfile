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

# Cloud Run scaling: concurrency matches gunicorn workers x threads
# in the Dockerfile. max-instances caps parallel instances and
# min-instances 1 avoids cold starts.
cpu := "2"
memory := "4Gi"
concurrency := "64"
timeout := "600"
min_instances := "1"
max_instances := "5"

# Deploy with Google Cloud Run
deploy:
    gcloud run deploy stk-draw --source . --region europe-west1 \
        --allow-unauthenticated \
        --cpu {{cpu}} --memory {{memory}} \
        --concurrency {{concurrency}} --timeout {{timeout}} \
        --min-instances {{min_instances}} --max-instances {{max_instances}}
