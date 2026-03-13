.PHONY: help dev-up dev-down migrate seed lint test clean

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

dev-up: ## Start all services with Docker Compose
	docker-compose up -d

dev-down: ## Stop all services
	docker-compose down

logs: ## View logs from all services
	docker-compose logs -f

migrate: ## Run database migrations
	docker-compose exec backend alembic upgrade head

migrate-create: ## Create new migration (usage: make migrate-create msg="description")
	docker-compose exec backend alembic revision --autogenerate -m "$(msg)"

seed: ## Seed demo data
	docker-compose exec backend python scripts/seed_demo_data.py

backend-shell: ## Open backend shell
	docker-compose exec backend bash

frontend-shell: ## Open frontend shell
	docker-compose exec frontend sh

clean: ## Remove all containers and volumes (⚠️  destroys data)
	docker-compose down -v
	docker system prune -f
