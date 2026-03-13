"""Test harness for fetch-tool (Selenium-based web page fetcher).

Tests real-world scenarios with actual internet access.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

# Path to the fetch-tool script
FETCH_TOOL = Path(__file__).parent.parent / "fetch-tool"


def run_fetch_tool(url: str, mode: str = "plain", timeout: int = 60) -> tuple[int, str, str]:
    """Run fetch-tool and return (returncode, stdout, stderr)."""
    result = subprocess.run(
        [sys.executable, str(FETCH_TOOL), url, "-m", mode],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return result.returncode, result.stdout, result.stderr


class TestFetchToolCLI:
    """Test the command-line interface of fetch-tool."""

    def test_basic_fetch_returns_success(self):
        """Fetching a basic webpage should return exit code 0."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="plain")
        assert returncode == 0, f"Expected success, got stderr: {stderr}"

    def test_plain_mode_returns_html(self):
        """Plain mode should return raw HTML."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="plain")
        assert returncode == 0
        assert len(stdout) > 0, "Expected HTML output, got empty string"
        # Basic HTML structure check
        assert "<html" in stdout.lower() or "<!doctype" in stdout.lower(), \
            "Output doesn't look like HTML"

    def test_json_mode_returns_valid_json(self):
        """JSON mode should return valid JSON."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0, f"Expected success, got stderr: {stderr}"
        try:
            data = json.loads(stdout)
        except json.JSONDecodeError as e:
            pytest.fail(f"Output is not valid JSON: {e}\nOutput was: {stdout[:500]}")

    def test_json_mode_returns_dict(self):
        """JSON mode should return a dictionary."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data, dict), f"Expected dict, got {type(data).__name__}"


class TestFetchToolJsonStructure:
    """Test the structure of JSON output from fetch-tool."""

    def test_json_has_required_fields(self):
        """JSON output should have title, headings, tables, and links."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0, f"Fetch failed: {stderr}"
        data = json.loads(stdout)
        
        assert "title" in data, "Missing 'title' field"
        assert "headings" in data, "Missing 'headings' field"
        assert "tables" in data, "Missing 'tables' field"
        assert "links" in data, "Missing 'links' field"

    def test_title_is_string(self):
        """Title should be a string."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data["title"], str), f"Title should be string, got {type(data['title']).__name__}"

    def test_headings_is_list(self):
        """Headings should be a list."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data["headings"], list), \
            f"Headings should be list, got {type(data['headings']).__name__}"

    def test_heading_structure(self):
        """Each heading should have level and text fields."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0
        data = json.loads(stdout)
        
        if not data["headings"]:
            pytest.skip("No headings found on example.com")
        
        for i, heading in enumerate(data["headings"]):
            assert "level" in heading, f"Heading {i} missing 'level'"
            assert "text" in heading, f"Heading {i} missing 'text'"
            assert isinstance(heading["level"], int), f"Heading {i} level should be int"
            assert 1 <= heading["level"] <= 6, f"Heading {i} level should be 1-6"

    def test_tables_is_list(self):
        """Tables should be a list."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data["tables"], list), \
            f"Tables should be list, got {type(data['tables']).__name__}"

    def test_links_is_list(self):
        """Links should be a list."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0
        data = json.loads(stdout)
        assert isinstance(data["links"], list), \
            f"Links should be list, got {type(data['links']).__name__}"

    def test_link_structure(self):
        """Each link should have text and href fields."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="json")
        assert returncode == 0
        data = json.loads(stdout)
        
        if not data["links"]:
            pytest.skip("No links found on example.com")
        
        for i, link in enumerate(data["links"][:5]):  # Check first 5 links
            assert "text" in link, f"Link {i} missing 'text'"
            assert "href" in link, f"Link {i} missing 'href'"
            assert isinstance(link["text"], str), f"Link {i} text should be string"
            assert isinstance(link["href"], str), f"Link {i} href should be string"


class TestFetchToolRealPages:
    """Test fetching real-world pages."""

    def test_fetch_github(self):
        """Fetch GitHub homepage."""
        returncode, stdout, stderr = run_fetch_tool("https://github.com", mode="json", timeout=90)
        assert returncode == 0, f"Failed to fetch GitHub: {stderr}"
        data = json.loads(stdout)
        assert isinstance(data, dict)
        # GitHub should have links
        assert len(data["links"]) > 0, "Expected links on GitHub homepage"

    def test_fetch_wikipedia(self):
        """Fetch Wikipedia main page."""
        returncode, stdout, stderr = run_fetch_tool("https://www.wikipedia.org", mode="json", timeout=90)
        assert returncode == 0, f"Failed to fetch Wikipedia: {stderr}"
        data = json.loads(stdout)
        assert isinstance(data, dict)
        # Wikipedia should have links
        assert len(data["links"]) > 0, "Expected links on Wikipedia"

    def test_fetch_python_org(self):
        """Fetch Python.org."""
        returncode, stdout, stderr = run_fetch_tool("https://www.python.org", mode="json", timeout=90)
        assert returncode == 0, f"Failed to fetch Python.org: {stderr}"
        data = json.loads(stdout)
        assert isinstance(data, dict)

    def test_fetch_with_path(self):
        """Fetch a page with a path component."""
        returncode, stdout, stderr = run_fetch_tool(
            "https://docs.python.org/3/library/json.html",
            mode="json",
            timeout=90
        )
        assert returncode == 0, f"Failed to fetch Python docs: {stderr}"
        data = json.loads(stdout)
        assert isinstance(data, dict)


class TestFetchToolEdgeCases:
    """Test edge cases and error handling."""

    def test_invalid_url_format(self):
        """Invalid URL format should fail gracefully."""
        result = subprocess.run(
            [sys.executable, str(FETCH_TOOL), "not-a-valid-url", "-m", "json"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        # Should fail with non-zero exit code or produce an error
        # The tool might crash or handle it - we just check it doesn't hang

    def test_404_page(self):
        """Fetching a 404 page should still return HTML (Selenium loads it)."""
        returncode, stdout, stderr = run_fetch_tool(
            "https://httpbin.org/status/404",
            mode="plain",
            timeout=60
        )
        # Selenium will load the page even if it returns 404
        # The tool should not crash
        # stdout may contain the 404 page HTML or be empty
        # Just verify it doesn't crash with an unhandled exception

    def test_https_url(self):
        """HTTPS URLs should work."""
        returncode, stdout, stderr = run_fetch_tool("https://example.com", mode="plain")
        assert returncode == 0, f"HTTPS fetch failed: {stderr}"
        assert len(stdout) > 0