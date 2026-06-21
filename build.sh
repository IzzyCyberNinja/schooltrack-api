#!/usr/bin/env bash
# Exit on error
set -o errexit

# Install Poetry if needed and dependencies
pip install --upgrade poetry
poetry install --no-root --no-interaction

# Optional: Run any pre-start commands (migrations, etc.)
# poetry run alembic upgrade head   # if you use Alembic
python -m pip install -r requirements.txt
python -m run.py