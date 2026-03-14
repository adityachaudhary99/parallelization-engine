.PHONY: help build up down logs ps scale init clean test lint submit-example

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Build Docker images
	docker compose build

up: ## Start all services
	docker compose up -d

down: ## Stop all services
	docker compose down

logs: ## Tail logs from all services
	docker compose logs -f

ps: ## Show running services
	docker compose ps

scale: ## Scale default workers (usage: make scale N=5)
	docker compose up -d --scale worker=$(N)

init: ## First-time setup: copy .env, build, and start
	@test -f .env || cp .env.example .env
	docker compose build
	docker compose up -d
	@echo ""
	@echo "Engine is running!"
	@echo "  RabbitMQ Management: http://localhost:15672"
	@echo "  Flower Dashboard:    http://localhost:5555"

clean: ## Stop services and remove volumes
	docker compose down -v

test: ## Run tests
	pytest tests/ -v

lint: ## Run linter
	ruff check src/ cli/ tests/

submit-example: ## Submit an example CPU task
	python -m cli.submit task src.tasks.cpu_intensive.prime_sieve --args '{"limit": 100000}'
