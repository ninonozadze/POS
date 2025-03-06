install: ## Install requirements
	python3 -m pip install --upgrade pip
	python3 -m pip install poetry
	poetry install --no-root

lock: ## Lock project dependencies
	poetry lock 

update: ## Update project dependencies
	poetry update

format: ## Run code formatters
	python3 -m poetry run ruff format app
	python3 -m poetry run ruff check  app --fix

	# python3 -m poetry run ruff format tests
	# python3 -m poetry run ruff check tests --fix

lint: ## Run code linters
	python3 -m poetry run ruff format app --check
	python3 -m poetry run ruff check app
	python3 -m poetry run mypy app

lint_tests: ## Run code linters on tests
	python3 -m poetry run ruff format tests --check
	python3 -m poetry run ruff check tests
	python3 -m poetry run mypy tests

run:
	python3 -m app

test:  ## Run tests with coverage
	poetry run pytest
