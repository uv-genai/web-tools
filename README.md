# Search Tool

A tiny command‑line utility that performs a Google search in **headless Chrome** using Selenium and prints the first *N* results as JSON. The JSON format is easy for downstream coding agents to consume – each entry contains a `title`, `url` and a short `snippet`.

## Features
- Fully headless – no UI is shown.
- Uses `webdriver-manager` to download the appropriate ChromeDriver automatically.
- Simple CLI: `search-tool "open source licenses" -n 5`
- Output is a JSON array, each element:
  ```json
  {
    "title": "...",
    "url": "https://...",
    "snippet": "..."
  }
  ```

## Project Structure
```
search_tool/
├─ pyproject.toml          # uv / hatchling configuration
├─ README.md
└─ src/
   └─ search_tool/
      ├─ __init__.py
      └─ main.py           # entry point
```

## Getting Started
1. **Install uv** (if you don't have it already):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
2. **Create a virtual environment and install dependencies**:
   ```bash
   cd search_tool
   uv venv
   source .venv/bin/activate   # on Windows: .venv\Scripts\activate
   uv sync   # installs selenium and webdriver-manager
   ```
3. **Run the tool**:
   ```bash
   uv run search-tool "python packaging" -n 3
   ```
   Or, after installing the script:
   ```bash
   uv run -m search_tool.main "python packaging" -n 3
   ```

## Development
- Linting & formatting: `uv run ruff check . && uv run ruff format .`
- Type‑checking: `uv run mypy src`
- Build (if you ever need a wheel): `uv build`

## License
MIT – see the `LICENSE` file for details.
