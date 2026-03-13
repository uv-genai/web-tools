# web-tools

A Python package providing four command‑line utilities:

* **search-tool** – performs a web search using the DuckDuckGo Instant Answer API. Returns instant answers from Wikipedia and curated sources as JSON.
* **ddg-search** – scrapes DuckDuckGo HTML search results for full web search. Returns results with `title`, `url`, and `snippet` as JSON.
* **fetch-tool** – fetches a single web page (headless Chrome) and returns either the raw HTML or a structured JSON representation of the page (title, headings, tables, links).
* **download-tool** – downloads a single file (via `wget` if available, otherwise `requests`) and can output a JSON summary (`url`, `dest`, `size`, `sha256`, `status`).

All tools output JSON in a format that is easy for downstream coding agents to consume.

## Installation

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository (or copy the folder) and cd into it
cd web-tools

# Create a virtual environment and install dependencies
uv venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
uv sync   # installs selenium, webdriver‑manager, beautifulsoup4, lxml, requests
```

## Usage

### search-tool (Instant Answers)

```bash
uv run search-tool "Python programming language" -n 5
```

* `-n/--num` – number of results to return (default 10).  
* Output is a JSON array of instant answers from Wikipedia and curated sources.
* **Note**: This uses the DuckDuckGo Instant Answer API, which only returns curated results. For full web search, use `ddg-search`.

### ddg-search (Full Web Search)

```bash
uv run ddg-search "open source licenses" -n 5
```

* `-n/--num` – number of results to return (default 10).  
* Output is a JSON array of objects with `title`, `url`, and `snippet`.
* Uses Selenium to scrape DuckDuckGo HTML search results for comprehensive web search.

### fetch-tool

```bash
# Plain HTML
uv run fetch-tool "https://example.com" -m plain

# Structured JSON
uv run fetch-tool "https://example.com" -m json
```

* `-m/--mode` – `plain` (default) returns raw HTML; `json` returns a JSON object with `title`, `headings`, `tables`, and `links`.

### download-tool

```bash
# Download a file (plain mode writes the file to the current directory)
uv run download-tool "https://example.com/file.zip"

# Download and get a JSON summary
uv run download-tool "https://example.com/file.zip" -m json
```

* `-o/--output` – specify a custom destination path.
* `-m/--mode` – `plain` (default) writes the file contents to stdout; `json` prints a JSON object with `url`, `dest`, `size`, `sha256`, and `status`.

## Project Structure

```
web-tools/
├─ pyproject.toml
├─ README.md
├─ AGENTS.md
├─ .gitignore
├─ src/
│   └─ web_tools/
│       ├─ __init__.py
│       ├─ main.py          # search-tool implementation (Instant Answer API)
│       ├─ ddg_search.py    # ddg-search implementation (HTML scraping)
│       ├─ fetch.py         # fetch-tool implementation
│       └─ download.py      # download-tool implementation
├─ tests/
│   ├─ __init__.py
│   ├─ conftest.py          # pytest configuration
│   ├─ test_search_tool.py  # search-tool tests (13 tests)
│   ├─ test_fetch_tool.py   # fetch-tool tests (18 tests)
│   ├─ test_download_tool.py # download-tool tests (20 tests)
│   ├─ README.md            # test harness documentation
│   └─ TEST_HARNESS.md      # detailed test documentation
├─ run_tests.py             # convenience test runner
├─ search-tool               # wrapper script
├─ ddg-search                # wrapper script
├─ fetch-tool                # wrapper script
└─ download-tool             # wrapper script
```

## Development

* **Lint & format**: `uv run ruff check . && uv run ruff format .`
* **Type check**: `uv run mypy src`

## Testing

The package includes a comprehensive test harness with 51 tests that use real internet access (no mocking).

### Install test dependencies

```bash
uv sync --extra dev
```

### Run all tests

```bash
# Using pytest directly
uv run pytest tests/ -v

# Using the convenience script
python run_tests.py
```

### Run specific test modules

```bash
python run_tests.py search   # search-tool tests only
python run_tests.py fetch    # fetch-tool tests only
python run_tests.py download # download-tool tests only
```

### Run with verbose output

```bash
python run_tests.py --verbose
```

### Include slow tests

```bash
python run_tests.py --slow
```

### Test requirements

- **Internet access** – All tests make real network requests
- **Chrome/Chromium** – Required for fetch-tool tests (Selenium)
- **wget** (optional) – download-tool prefers wget but falls back to requests

## License

MIT – see the `LICENSE` file for details.