.PHONY: help init-db migrate upgrade downgrade revision create-migration reset-db

help:
	@echo "Available commands:"
	@echo "  make init-db          - Initialize database (create tables)"
	@echo "  make migrate           - Create a new migration (auto-generate)"
	@echo "  make upgrade           - Apply all pending migrations"
	@echo "  make downgrade         - Rollback last migration"
	@echo "  make revision          - Create an empty migration file"
	@echo "  make create-migration  - Create migration with message (usage: make create-migration MESSAGE='your message')"
	@echo "  make reset-db          - Drop all tables and recreate (WARNING: deletes all data)"

init-db:
	@echo "Initializing database..."
	@python -c "from app.db.base import engine, Base; from app.models import User; Base.metadata.create_all(bind=engine)"
	@echo "Database initialized!"

migrate:
	@echo "Creating migration..."
	@alembic revision --autogenerate -m "auto migration"

upgrade:
	@echo "Applying migrations..."
	@alembic upgrade head
	@echo "Migrations applied!"

downgrade:
	@echo "Rolling back last migration..."
	@alembic downgrade -1
	@echo "Migration rolled back!"

revision:
	@echo "Creating empty migration..."
	@alembic revision

create-migration:
	@if [ -z "$(MESSAGE)" ]; then \
		echo "Error: MESSAGE is required. Usage: make create-migration MESSAGE='your message'"; \
		exit 1; \
	fi
	@echo "Creating migration: $(MESSAGE)"
	@alembic revision --autogenerate -m "$(MESSAGE)"

reset-db:
	@echo "WARNING: This will delete all data!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		echo "Dropping all tables..."; \
		alembic downgrade base; \
		echo "Recreating database..."; \
		alembic upgrade head; \
		echo "Database reset complete!"; \
	else \
		echo "Cancelled."; \
	fi
