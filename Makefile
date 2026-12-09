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