# web-tools

A Python package providing two command‑line utilities:

* **search-tool** – performs a web search (DuckDuckGo Instant Answer API) and returns the first N results as JSON.
* **fetch-tool** – fetches a single web page (headless Chrome) and returns either the raw HTML or a structured JSON representation of the page (title, headings, tables, links).

Both tools output JSON in a format that is easy for downstream coding agents to consume.

## Installation

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository (or copy the folder) and cd into it
cd web-tools

# Create a virtual environment and install dependencies
uv venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
uv sync   # installs selenium, webdriver‑manager, beautifulsoup4, lxml
```

## Usage

### search-tool

```bash
uv run search-tool "open source licenses" -n 5
```

* `-n/--num` – number of results to return (default 10).  
* Output is a JSON array of objects with `title`, `url`, and `snippet`.

### fetch-tool

```bash
# Plain HTML
uv run fetch-tool "https://example.com" -m plain

# Structured JSON
uv run fetch-tool "https://example.com" -m json
```

* `-m/--mode` – `plain` (default) returns raw HTML; `json` returns a JSON object with `title`, `headings`, `tables`, and `links`.

## Project Structure

```
web-tools/
├─ pyproject.toml
├─ README.md
├─ .gitignore
├─ src/
│   └─ web_tools/
│       ├─ __init__.py
│       ├─ main.py          # search-tool implementation
│       └─ fetch.py         # fetch-tool implementation
├─ search-tool               # wrapper script
└─ fetch-tool                # wrapper script
```

## Development

* **Lint & format**: `uv run ruff check . && uv run ruff format .`
* **Type check**: `uv run mypy src`
* **Run tests** (if added): `uv run pytest`

## License

MIT – see the `LICENSE` file for details.
