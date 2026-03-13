# AGENTS.md – web-tools package

## Project description
`web-tools` is a small Python package that bundles three command‑line utilities for working with web content:

1. **search‑tool** – performs a web search using the DuckDuckGo Instant Answer API and returns the first N results as JSON.
2. **fetch‑tool** – loads a single web page with headless Chrome (Selenium) and returns either the raw HTML or a structured JSON representation (title, headings, tables, links).
3. **download‑tool** – downloads a single file (prefers `wget` when available, otherwise falls back to `requests`) and can emit a JSON summary containing URL, destination path, file size, SHA‑256 hash, and status.

All tools output machine‑readable JSON that downstream coding agents can easily consume.

The package includes a comprehensive test harness (51 tests) that validates all three tools using real internet access without mocking.

## Design decisions
- **Unified CLI experience** – All utilities are exposed via console scripts (`search-tool`, `fetch-tool`, `download-tool`) so agents can discover them uniformly.
- **Minimal external dependencies** – `search-tool` uses the DuckDuckGo public API (no Selenium). `fetch-tool` uses Selenium only when JavaScript rendering is required. `download-tool` prefers the system `wget` binary for speed and reliability, with a pure‑Python `requests` fallback.
- **JSON‑first output** – Even the plain‑mode of `download-tool` can be piped, while the default mode for the other tools is JSON, facilitating downstream parsing.
- **Versioned packaging** – Managed with `uv` and Hatchling, ensuring reproducible builds.
- **Real-world testing** – Test harness uses actual network requests without mocking to validate real behavior. Tests have timeout protection and use temporary directories for file downloads.

## Implementation details
- **`src/web_tools/main.py`** – Implements the DuckDuckGo API call, parses the JSON response, and prints a list of result objects.
- **`src/web_tools/fetch.py`** – Builds a headless Chrome driver, navigates to the URL, extracts title, headings, tables, and links with BeautifulSoup, and prints either raw HTML or a JSON structure.
- **`src/web_tools/download.py`** – Detects `wget` via `shutil.which`; if missing, uses `requests.get` with streaming. After download, computes file size and SHA‑256 hash, then returns a JSON summary.
- **Wrapper scripts** (`search-tool`, `fetch-tool`, `download-tool`) simply adjust `sys.argv[0]` and invoke the appropriate `main` function from the package.
- **Test harness** (`tests/`) – Contains pytest-based tests for all three tools:
  - `tests/test_search_tool.py` – 13 tests for DuckDuckGo search (CLI, result structure, real queries, edge cases)
  - `tests/test_fetch_tool.py` – 18 tests for Selenium fetcher (CLI, JSON structure, real pages, edge cases)
  - `tests/test_download_tool.py` – 20 tests for file downloader (CLI, JSON structure, real downloads, path handling)
  - `tests/conftest.py` – Pytest configuration with custom markers for slow tests
  - `run_tests.py` – Convenience test runner script

## Changelog
- **v0.1.7** – Added comprehensive test harness with 51 tests (no mocking, real internet access). Added pytest and pytest-timeout as dev dependencies. Added `run_tests.py` convenience script.
- **v0.1.6** – Added `download-tool` wrapper, updated README, bumped version, added AGENTS.md.
- **v0.1.5** – Implemented `download-tool` functionality, added JSON summary mode, updated README.
- **v0.1.4** – Renamed package to `web-tools` and added fetch‑tool.
- **v0.1.3** – Switched search‑tool to use DuckDuckGo API instead of Google scraping.
- **v0.1.2** – Fixed Selenium ChromeDriver initialization.
- **v0.1.1** – Added console script entry for `search-tool`.
- **v0.1.0** – Initial project scaffolding.
