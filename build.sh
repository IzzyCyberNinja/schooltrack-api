#!/usr/bin/env bash
# Exit on error
set -o errexit

# poetry run alembic upgrade head   # if you use Alembic
python -m pip install -r requirements.txt
python -m run.py