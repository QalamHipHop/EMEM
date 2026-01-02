# =============================================================================
# Makefile for Solana Meme Coin AI Agent
# Author: qalamhiphop
# =============================================================================

.PHONY: help setup run test clean lint format deploy logs status check

# Default target
help:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║       Solana Meme Coin AI Agent - Available Commands       ║"
	@echo "║                    by qalamhiphop                          ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "📦 Setup & Installation:"
	@echo "   make setup        - Install dependencies and create env"
	@echo "   make venv         - Create virtual environment only"
	@echo ""
	@echo "🚀 Run & Execute:"
	@echo "   make run          - Run the agent (uses venv)"
	@echo "   make debug        - Run with verbose logging"
	@echo "   make dry-run      - Run in dry-run mode"
	@echo ""
	@echo "🧪 Testing:"
	@echo "   make test         - Run all tests"
	@echo "   make test-coverage- Run tests with coverage"
	@echo ""
	@echo "🔧 Development:"
	@echo "   make lint         - Check code style"
	@echo "   make format       - Format code with Black"
	@echo "   make check        - Run all checks"
	@echo ""
	@echo "🧹 Cleanup:"
	@echo "   make clean        - Remove cache and temp files"
	@echo "   make clean-all    - Remove venv and all cache"
	@echo ""
	@echo "📊 Monitoring:"
	@echo "   make logs         - Show live logs"
	@echo "   make status       - Show project status"
	@echo ""
	@echo "☁️ Deployment:"
	@echo "   make deploy       - Prepare for GitHub"
	@echo ""

# Setup
setup: venv requirements.txt
	@echo "Installing dependencies..."
	./setup.sh

# Create virtual environment
venv:
	@echo "Creating virtual environment..."
	python3 -m venv venv
	@echo "Virtual environment created. Run 'source venv/bin/activate' to use it."

# Run the agent
run: venv
	@echo "Starting Solana Meme Coin AI Agent..."
	source venv/bin/activate && python src/main.py

# Run in debug mode
debug: venv
	@echo "Starting in DEBUG mode..."
	source venv/bin/activate && LOG_LEVEL=DEBUG python src/main.py

# Run in dry-run mode
dry-run: venv
	@echo "Starting in DRY-RUN mode..."
	source venv/bin/activate && DRY_RUN=true python src/main.py

# Run tests
test: venv
	@echo "Running tests..."
	source venv/bin/activate && python -m pytest tests/ -v

# Run tests with coverage
test-coverage: venv
	@echo "Running tests with coverage..."
	source venv/bin/activate && python -m pytest tests/ --cov=src --cov-report=html

# Lint code
lint: venv
	@echo "Linting code..."
	source venv/bin/activate && python -m flake8 src/ --max-line-length=100 --exclude=__pycache__

# Format code
format: venv
	@echo "Formatting code with Black..."
	source venv/bin/activate && python -m black src/ --line-length 100

# Run all checks
check: venv lint test
	@echo ""
	@echo "✅ All checks passed!"

# Clean cache files
clean:
	@echo "Cleaning cache files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name ".pytest_cache" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .coverage 2>/dev/null || true
	rm -rf htmlcov/ 2>/dev/null || true
	@echo "✅ Cache cleaned"

# Clean everything including venv
clean-all: clean
	@echo "Removing virtual environment..."
	rm -rf venv/
	@echo "✅ Everything cleaned"

# Show logs
logs:
	@echo "Showing live logs (Ctrl+C to exit)..."
	tail -f agent.log

# Show project status
status:
	@echo "📊 Project Status"
	@echo "================"
	@echo ""
	@echo "Python version:"
	@python3 --version
	@echo ""
	@echo "Virtual environment:"
	@[ -d "venv" ] && echo "✅ venv exists" || echo "❌ venv missing (run 'make setup')"
	@echo ""
	@echo "Dependencies:"
	@[ -f "requirements.txt" ] && echo "✅ requirements.txt exists" || echo "❌ requirements.txt missing"
	@echo ""
	@echo "Environment file:"
	@[ -f ".env" ] && echo "✅ .env exists" || echo "⚠️ .env missing (copy .env.example and edit)"
	@echo ""
	@echo "Git status:"
	@git status --short 2>/dev/null || echo "Not a git repository"
	@echo ""
	@echo "Disk usage:"
	@du -sh . 2>/dev/null || echo "N/A"

# Deploy preparation
deploy:
	@echo "Preparing for deployment..."
	chmod +x deploy.sh
	./deploy.sh
