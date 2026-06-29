.PHONY: help setup scrape serve launch config reset clean
.DEFAULT_GOAL := help

help:
	@echo "Job-scraper — local macOS commands:"
	@echo "  make setup    Create venv, install deps, initialize the database"
	@echo "  make scrape   Run all scrapers to collect offers into the DB"
	@echo "  make serve    Browse/filter offers in the web UI (http://127.0.0.1:8000)"
	@echo "  make launch   One-shot: start the app, open the browser, and fetch fresh jobs"
	@echo "  make config   Open config.json in your default editor"
	@echo "  make reset    Delete the SQLite database to start fresh"
	@echo "  make clean    Remove the virtualenv and Python caches"

setup:
	./setup.sh

scrape:
	./scrape.sh

serve:
	./serve.sh

launch:
	./launch.command

config:
	open config.json

reset:
	rm -f database.db && echo "Deleted database.db — run 'make setup' (or scrape) to recreate it."

clean:
	rm -rf .venv
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
	@echo "Removed .venv and __pycache__ directories."
