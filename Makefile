FRONTEND := frontend
BACKEND := backend

.PHONY: install lint lint-frontend lint-backend fmt fmt-frontend fmt-backend typecheck typecheck-frontend typecheck-backend check

install:
	cd $(FRONTEND) && pnpm install
	cd $(BACKEND) && uv sync || true

lint: lint-frontend lint-backend

lint-frontend:
	cd $(FRONTEND) && pnpm lint

lint-backend:
	cd $(BACKEND) && uv run ruff check app

fmt: fmt-frontend fmt-backend

fmt-frontend:
	cd $(FRONTEND) && pnpm format

fmt-backend:
	cd $(BACKEND) && uv run ruff format app

typecheck: typecheck-frontend typecheck-backend

typecheck-frontend:
	cd $(FRONTEND) && pnpm check

typecheck-backend:
	cd $(BACKEND) && uv run mypy app

check: lint typecheck
