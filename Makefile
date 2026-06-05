.PHONY: help install test lint clean build dist

help:
	@echo "BinVault-CLI - Available Commands:"
	@echo ""
	@echo "  make install    Install in development mode"
	@echo "  make test       Run test suite"
	@echo "  make lint       Run linting checks"
	@echo "  make clean      Clean build artifacts"
	@echo "  make build      Build distribution packages"
	@echo "  make dist       Create source and wheel distributions"
	@echo ""

install:
	pip install -e .

test:
	python -m pytest tests/ -v --tb=short
	# Fallback to unittest if pytest not available
	python -m unittest discover tests/ -v

lint:
	python -m py_compile binvault.py
	@echo "✅ Syntax check passed"

clean:
	rm -rf build/ dist/ *.egg-info/ __pycache__/ .pytest_cache/
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -delete

build: clean
	python setup.py sdist bdist_wheel

dist: build
	@echo "📦 Distribution packages built in dist/"

run:
	python binvault.py --help
