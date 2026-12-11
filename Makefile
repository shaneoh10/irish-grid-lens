.PHONY: fmt lint test up down

fmt:
	cd backend && uv run ruff format . && uv run ruff check --fix .

lint:
	cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app tests

test:
	cd backend && uv run pytest

up:
	docker compose up --build

down:
	docker compose down

migrate:
	cd backend && uv run alembic upgrade head

reset-db:
	docker compose down -v
	docker compose up -d --wait db
	cd backend && uv run alembic upgrade head

db-check:
	docker compose exec db psql -U grid -d grid -c '\dt'
	docker compose exec db psql -U grid -d grid -c 'select * from fuel_mix;'
	docker compose exec db psql -U grid -d grid -c 'select count(*), min(effective_at), max(effective_at) from system_demand;'

ingest:
	cd backend && uv run python -m app.ingest.run

lambda-build:
	docker build --platform linux/amd64 -f backend/Dockerfile.lambda -t grid-lambda:local backend
