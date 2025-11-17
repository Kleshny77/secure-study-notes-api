.PHONY: help build up down test lint scan clean

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

build: ## Build Docker image
	docker build -t study-notes-api:latest .

up: ## Start services with docker-compose
	docker compose up -d

down: ## Stop services with docker-compose
	docker compose down

logs: ## Show logs
	docker compose logs -f

test: ## Run tests in container
	docker compose exec app pytest -q

lint: ## Run Hadolint on Dockerfile
	hadolint Dockerfile || docker run --rm -i hadolint/hadolint < Dockerfile

scan: ## Run Trivy scan on image
	docker build -t study-notes-api:latest .
	trivy image study-notes-api:latest

clean: ## Remove containers and images
	docker compose down -v
	docker rmi study-notes-api:latest || true
