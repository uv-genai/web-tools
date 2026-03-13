# Test Harness Documentation

## Overview

A comprehensive test harness for validating the web-tools package. All tests use real internet access without mocking.

## Files Created

| File | Description |
|------|-------------|
| `tests/__init__.py` | Test package marker |
| `tests/conftest.py` | Pytest configuration with custom markers |
| `tests/test_search_tool.py` | 13 tests for search-tool (DuckDuckGo API) |
| `tests/test_fetch_tool.py` | 18 tests for fetch-tool (Selenium page fetcher) |
| `tests/test_download_tool.py` | 20 tests for download-tool (file downloader) |
| `tests/README.md` | Documentation for the test harness |
| `run_tests.py` | Convenience test runner script |

## Test Categories

### Search Tool (13 tests)

**TestSearchToolCLI**
- `test_basic_search_returns_success` - A basic search query should return exit code 0
- `test_output_is_valid_json` - Output should be valid JSON
- `test_output_is_a_list` - Output should be a JSON list
- `test_respects_limit_parameter` - Should return at most N results

**TestSearchToolResultStructure**
- `test_result_has_required_fields` - Each result should have title, url, and snippet fields
- `test_url_is_valid_string` - URL field should be a non-empty string
- `test_title_is_string` - Title field should be a string

**TestSearchToolRealQueries**
- `test_tech_query` - Search for a technical term
- `test_multi_word_query` - Search with multiple words
- `test_special_characters_in_query` - Search with special characters
- `test_numeric_query` - Search with numbers

**TestSearchToolEdgeCases**
- `test_empty_query_exits_with_error` - Empty query should fail gracefully
- `test_large_limit_parameter` - Large limit should still work

### Fetch Tool (18 tests)

**TestFetchToolCLI**
- `test_basic_fetch_returns_success` - Fetching a basic webpage should return exit code 0
- `test_plain_mode_returns_html` - Plain mode should return raw HTML
- `test_json_mode_returns_valid_json` - JSON mode should return valid JSON
- `test_json_mode_returns_dict` - JSON mode should return a dictionary

**TestFetchToolJsonStructure**
- `test_json_has_required_fields` - JSON output should have title, headings, tables, and links
- `test_title_is_string` - Title should be a string
- `test_headings_is_list` - Headings should be a list
- `test_heading_structure` - Each heading should have level and text fields
- `test_tables_is_list` - Tables should be a list
- `test_links_is_list` - Links should be a list
- `test_link_structure` - Each link should have text and href fields

**TestFetchToolRealPages**
- `test_fetch_github` - Fetch GitHub homepage
- `test_fetch_wikipedia` - Fetch Wikipedia main page
- `test_fetch_python_org` - Fetch Python.org
- `test_fetch_with_path` - Fetch a page with a path component

**TestFetchToolEdgeCases**
- `test_invalid_url_format` - Invalid URL format should fail gracefully
- `test_404_page` - Fetching a 404 page should still return HTML
- `test_https_url` - HTTPS URLs should work

### Download Tool (20 tests)

**TestDownloadToolCLI**
- `test_json_mode_returns_valid_json` - JSON mode should return valid JSON
- `test_json_mode_returns_dict` - JSON mode should return a dictionary
- `test_output_file_created` - Download should create output file

**TestDownloadToolJsonStructure**
- `test_json_has_required_fields` - JSON output should have all required fields
- `test_status_field` - Status should be 'ok' on successful download
- `test_size_field` - Size should be an integer representing file size
- `test_sha256_field` - SHA256 should be a valid hex string
- `test_sha256_matches_file` - SHA256 in JSON should match actual file hash
- `test_size_matches_file` - Size in JSON should match actual file size

**TestDownloadToolRealDownloads**
- `test_download_text_file` - Download a simple text file
- `test_download_html_page` - Download an HTML page
- `test_download_binary_file` - Download a binary file (image)
- `test_plain_mode_outputs_content` - Plain mode should output file content to stdout

**TestDownloadToolOutputPath**
- `test_custom_output_path` - Should use custom output path when specified
- `test_creates_parent_directories` - Should create parent directories if they don't exist
- `test_default_output_is_url_basename` - When no output specified, should use URL basename

**TestDownloadToolEdgeCases**
- `test_invalid_url` - Invalid URL should fail gracefully and report error in JSON
- `test_nonexistent_domain` - Non-existent domain should fail gracefully
- `test_overwrite_existing_file` - Should handle overwriting existing file

**TestDownloadToolLargeFiles** (marked as slow)
- `test_download_larger_file` - Download a moderately sized file (10KB)

## Running Tests

### Run all tests
```bash
uv run pytest tests/ -v
```

### Run specific tool tests
```bash
python run_tests.py search
python run_tests.py fetch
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

### Run specific test classes
```bash
uv run pytest tests/test_search_tool.py::TestSearchToolCLI -v
```

### Run specific test methods
```bash
uv run pytest tests/test_search_tool.py::TestSearchToolCLI::test_output_is_valid_json -v
```

## Dependencies Added

Added to `pyproject.toml` under `[project.optional-dependencies]`:
- `pytest>=7.0.0`
- `pytest-timeout>=2.0.0`

Install with:
```bash
uv sync --extra dev
```

## Test Results

```
================== 50 passed, 1 skipped in 104.98s (0:01:44) ===================
```

- **50 tests passed**
- **1 test skipped** (slow test - requires `--run-slow` flag)
- **0 tests failed**

## Requirements

- **Internet Access** - All tests require an active internet connection
- **Chrome/Chromium** - fetch-tool tests require Chrome or Chromium installed
- **wget** (optional) - download-tool prefers wget but falls back to requests
- **Time** - Full test suite takes ~2 minutes due to network latency

## Test Design Principles

1. **No Mocking** - All tests make real network requests to validate actual behavior
2. **Timeout Protection** - Tests have timeouts (120s default) to prevent hanging on slow networks
3. **Temporary Files** - Download tests use temp directories that are automatically cleaned up
4. **Idempotent** - Tests should be runnable multiple times without side effects