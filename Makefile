# Maklefile for managing the project

.PHONY: default install run run-backend run-frontend

default: install

install:
	@echo "Installing backend (uv)..."
	cd backend && uv sync --dev
	@echo "Installing frontend (npm)..."
	cd frontend && npm ci
	@echo "Creating and seeding database and tables..."
	$(MAKE) create-tables
	$(MAKE) seed-words
	@echo "Installation complete."

run:
	@echo "Starting both backend and frontend..."
	@echo "Press Ctrl+C to stop."
	@echo ""
	npx concurrently --kill-others-on-fail \
		"cd backend && uv run python app/main.py" \
		"cd frontend && npx wait-on http-get://localhost:8000/health && echo 'Backend ready → starting React' && npm run dev -- --open" \
		--names "Backend,Frontend" \
		--prefix "[{name}] " \
		--prefix-colors "blue.bold,green.bold"

run-backend:
	cd backend && uv run python app/main.py

run-frontend:
	cd frontend && npm run dev

# Your scripts
create-tables seed-words update-words clear-games:
	cd backend && uv run $@

clean:
	rm -rf backend/.venv frontend/node_modules
	rm -f backend/app/instance/*
	@echo "Cleaned up the project."