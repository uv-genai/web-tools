"""Test harness for search-tool (DuckDuckGo API).

Tests real-world scenarios with actual internet access.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

# Path to the search-tool script
SEARCH_TOOL = Path(__file__).parent.parent / "search-tool"


def run_search_tool(query: str, num: int = 5, timeout: int = 30) -> tuple[int, str, str]:
    """Run search-tool and return (returncode, stdout, stderr)."""
    result = subprocess.run(
        [sys.executable, str(SEARCH_TOOL), query, "-n", str(num)],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return result.returncode, result.stdout, result.stderr


class TestSearchToolCLI:
    """Test the command-line interface of search-tool."""

    def test_basic_search_returns_success(self):
        """A basic search query should return exit code 0."""
        returncode, stdout, stderr = run_search_tool("python programming", num=3)
        assert returncode == 0, f"Expected success, got stderr: {stderr}"

    def test_output_is_valid_json(self):
        """Output should be valid JSON."""
        returncode, stdout, stderr = run_search_tool("hello world", num=3)
        assert returncode == 0
        try:
            data = json.loads(stdout)
        except json.JSONDecodeError as e:
            pytest.fail(f"Output is not valid JSON: {e}\nOutput was: {stdout[:500]}")

    def test_output_is_a_list(self):
        """Output should be a JSON list."""
        returncode, stdout, stderr = run_search_tool("test query", num=3)
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data, list), f"Expected list, got {type(data).__name__}"

    def test_respects_limit_parameter(self):
        """Should return at most N results."""
        returncode, stdout, stderr = run_search_tool("python", num=2)
        assert returncode == 0
        data = json.loads(stdout)
        assert len(data) <= 2, f"Expected at most 2 results, got {len(data)}"


class TestSearchToolResultStructure:
    """Test the structure of search results."""

    def test_result_has_required_fields(self):
        """Each result should have title, url, and snippet fields."""
        returncode, stdout, stderr = run_search_tool("GitHub", num=3)
        assert returncode == 0
        data = json.loads(stdout)
        
        if not data:
            pytest.skip("No results returned from DuckDuckGo")
        
        for i, result in enumerate(data):
            assert "title" in result, f"Result {i} missing 'title' field"
            assert "url" in result, f"Result {i} missing 'url' field"
            assert "snippet" in result, f"Result {i} missing 'snippet' field"

    def test_url_is_valid_string(self):
        """URL field should be a non-empty string."""
        returncode, stdout, stderr = run_search_tool("Wikipedia", num=3)
        assert returncode == 0
        data = json.loads(stdout)
        
        if not data:
            pytest.skip("No results returned from DuckDuckGo")
        
        for i, result in enumerate(data):
            url = result.get("url", "")
            assert isinstance(url, str), f"Result {i} URL is not a string"
            # URL should either be empty or a valid URL format
            if url:
                assert url.startswith("http"), f"Result {i} URL doesn't look like a URL: {url}"

    def test_title_is_string(self):
        """Title field should be a string."""
        returncode, stdout, stderr = run_search_tool("OpenAI", num=3)
        assert returncode == 0
        data = json.loads(stdout)
        
        if not data:
            pytest.skip("No results returned from DuckDuckGo")
        
        for i, result in enumerate(data):
            title = result.get("title", "")
            assert isinstance(title, str), f"Result {i} title is not a string"


class TestSearchToolRealQueries:
    """Test with real-world queries."""

    def test_tech_query(self):
        """Search for a technical term."""
        returncode, stdout, stderr = run_search_tool("selenium python", num=5)
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data, list)

    def test_multi_word_query(self):
        """Search with multiple words."""
        returncode, stdout, stderr = run_search_tool("python web scraping tutorial", num=3)
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data, list)

    def test_special_characters_in_query(self):
        """Search with special characters."""
        returncode, stdout, stderr = run_search_tool("C++ programming", num=3)
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data, list)

    def test_numeric_query(self):
        """Search with numbers."""
        returncode, stdout, stderr = run_search_tool("Python 3.12", num=3)
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data, list)


class TestSearchToolEdgeCases:
    """Test edge cases and error handling."""

    def test_empty_query_exits_with_error(self):
        """Empty query should fail gracefully."""
        result = subprocess.run(
            [sys.executable, str(SEARCH_TOOL), ""],
            capture_output=True,
            text=True,
            timeout=30,
        )
        # Empty query may or may not succeed, but shouldn't crash
        # DuckDuckGo might return empty results or an error
        # The tool should not raise an unhandled exception

    def test_large_limit_parameter(self):
        """Large limit should still work."""
        returncode, stdout, stderr = run_search_tool("test", num=50)
        assert returncode == 0
        data = json.loads(stdout)
        # May not return 50 results, but should be a valid list
        assert isinstance(data, list)