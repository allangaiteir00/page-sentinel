.PHONY: help dev stop build shell migrate makemigrations test lint createsuperuser logs collectstatic

help: ## Exibe esta ajuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev: ## Sobe o ambiente de desenvolvimento
	cp -n .env.example .env 2>/dev/null || true
	docker compose up --build

stop: ## Para todos os containers
	docker compose down

build: ## Reconstrói as imagens Docker
	docker compose build

shell: ## Abre Django shell_plus no container web
	docker compose run --rm web python manage.py shell

migrate: ## Aplica migrations pendentes
	docker compose run --rm web python manage.py migrate

makemigrations: ## Cria novas migrations
	docker compose run --rm web python manage.py makemigrations

test: ## Roda suíte de testes com cobertura
	docker compose run --rm web pytest --cov=apps --cov-report=term-missing -v

lint: ## Verifica estilo com ruff e black
	docker compose run --rm web ruff check . && docker compose run --rm web black --check .

createsuperuser: ## Cria superusuário Django
	docker compose run --rm web python manage.py createsuperuser

logs: ## Exibe logs do serviço web em tempo real
	docker compose logs -f web

collectstatic: ## Coleta arquivos estáticos
	docker compose run --rm web python manage.py collectstatic --noinput
