# Web-Tools Test Harness

This directory contains the test suite for the web-tools package. The tests are designed to validate the correctness of the three CLI tools by testing real-world scenarios with actual internet access.

## Test Files

- `test_search_tool.py` - Tests for the DuckDuckGo search tool
- `test_fetch_tool.py` - Tests for the Selenium-based web page fetcher
- `test_download_tool.py` - Tests for the file downloader

## Prerequisites

Install the test dependencies:

```bash
uv sync --extra dev
# or
pip install -e ".[dev]"
```

## Running Tests

### Run all tests

```bash
# Using the test runner script
python run_tests.py

# Or using pytest directly
uv run pytest tests/ -v
```

### Run specific test modules

```bash
# Search tool tests only
python run_tests.py search

# Fetch tool tests only
python run_tests.py fetch

# Download tool tests only
python run_tests.py download
```

### Run with verbose output

```bash
python run_tests.py --verbose
```

### Include slow tests

```bash
python run_tests.py --slow
```

### Run specific test classes or methods

```bash
# Run a specific test class
uv run pytest tests/test_search_tool.py::TestSearchToolCLI -v

# Run a specific test method
uv run pytest tests/test_search_tool.py::TestSearchToolCLI::test_output_is_valid_json -v
```

## Test Categories

### Search Tool Tests (`test_search_tool.py`)

- **TestSearchToolCLI** - Basic CLI functionality
- **TestSearchToolResultStructure** - Result format validation
- **TestSearchToolRealQueries** - Real-world search queries
- **TestSearchToolEdgeCases** - Edge cases and error handling

### Fetch Tool Tests (`test_fetch_tool.py`)

- **TestFetchToolCLI** - Basic CLI functionality
- **TestFetchToolJsonStructure** - JSON output structure validation
- **TestFetchToolRealPages** - Fetching real-world pages
- **TestFetchToolEdgeCases** - Edge cases and error handling

### Download Tool Tests (`test_download_tool.py`)

- **TestDownloadToolCLI** - Basic CLI functionality
- **TestDownloadToolJsonStructure** - JSON output structure validation
- **TestDownloadToolRealDownloads** - Downloading real files
- **TestDownloadToolOutputPath** - Output path handling
- **TestDownloadToolEdgeCases** - Edge cases and error handling
- **TestDownloadToolLargeFiles** - Large file downloads (marked as slow)

## Test Design Principles

1. **No Mocking** - All tests make real network requests to validate actual behavior
2. **Timeout Protection** - Tests have timeouts to prevent hanging on slow networks
3. **Temporary Files** - Download tests use temp directories that are automatically cleaned up
4. **Idempotent** - Tests should be runnable multiple times without side effects

## Requirements

- **Internet Access** - All tests require an active internet connection
- **Chrome/Chromium** - fetch-tool tests require Chrome or Chromium installed
- **wget** (optional) - download-tool prefers wget but falls back to requests
- **Time** - Full test suite may take several minutes due to network latency

## Continuous Integration

For CI environments, consider:

```bash
# Run with longer timeouts
uv run pytest tests/ -v --timeout=300 --timeout-method=thread

# Skip slow tests in CI
uv run pytest tests/ -v -m "not slow"
```