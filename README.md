# Codex

A lightweight knowledge base with a searchable web interface. Entries are stored in a JSON file and exposed through a Flask powered site as well as a small JSON API.

## Getting started

1. Install dependencies and the development extras (optional):
   ```bash
   python -m pip install -r requirements.txt
   ```
2. Run the web server:
   ```bash
   flask --app codex.web:create_app run --debug
   ```
   or directly with Python:
   ```bash
   python -m flask --app codex.web:create_app run
   ```
3. Visit <http://127.0.0.1:5000> to browse the codex. Use the search bar and category selector to filter entries or access `/api/entries` for a JSON feed.

## Tests

The project includes a small pytest suite for the core search behaviour:

```bash
pytest
```

## Project layout

```
codex/
├── core.py          # Codex data model and search helpers
├── web.py           # Flask application factory and routes
├── data/codex.json  # Sample entries shipped with the repository
├── templates/       # Jinja templates for the UI
└── static/          # CSS styles used by the templates
```
