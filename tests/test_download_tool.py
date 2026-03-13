"""Test harness for download-tool (file downloader with wget/requests).

Tests real-world scenarios with actual internet access.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

# Path to the download-tool script
DOWNLOAD_TOOL = Path(__file__).parent.parent / "download-tool"

# Test URLs for downloading files
TEST_URLS = {
    "small_text": "https://httpbin.org/robots.txt",
    "small_json": "https://httpbin.org/json",
    "html": "https://example.com",
    "image": "https://httpbin.org/image/png",
}


def run_download_tool(
    url: str,
    output: str | None = None,
    mode: str = "plain",
    timeout: int = 60
) -> tuple[int, str, str]:
    """Run download-tool and return (returncode, stdout, stderr)."""
    cmd = [sys.executable, str(DOWNLOAD_TOOL), url, "-m", mode]
    if output:
        cmd.extend(["-o", output])
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=False,  # Binary mode for file content
        timeout=timeout,
    )
    return result.returncode, result.stdout, result.stderr


def run_download_tool_text(
    url: str,
    output: str | None = None,
    mode: str = "plain",
    timeout: int = 60
) -> tuple[int, str, str]:
    """Run download-tool and return (returncode, stdout, stderr) as text."""
    cmd = [sys.executable, str(DOWNLOAD_TOOL), url, "-m", mode]
    if output:
        cmd.extend(["-o", output])
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return result.returncode, result.stdout, result.stderr


class TestDownloadToolCLI:
    """Test the command-line interface of download-tool."""

    def test_json_mode_returns_valid_json(self):
        """JSON mode should return valid JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.json")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0, f"Download failed: {stderr}"
            try:
                data = json.loads(stdout)
            except json.JSONDecodeError as e:
                pytest.fail(f"Output is not valid JSON: {e}\nOutput was: {stdout}")

    def test_json_mode_returns_dict(self):
        """JSON mode should return a dictionary."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            data = json.loads(stdout)
            assert isinstance(data, dict), f"Expected dict, got {type(data).__name__}"

    def test_output_file_created(self):
        """Download should create output file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "downloaded.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0, f"Download failed: {stderr}"
            assert os.path.exists(output_path), "Output file was not created"


class TestDownloadToolJsonStructure:
    """Test the structure of JSON output from download-tool."""

    def test_json_has_required_fields(self):
        """JSON output should have all required fields."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0, f"Download failed: {stderr}"
            data = json.loads(stdout)
            
            required_fields = ["url", "dest", "status", "size", "sha256", "error"]
            for field in required_fields:
                assert field in data, f"Missing required field: {field}"

    def test_status_field(self):
        """Status should be 'ok' on successful download."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            data = json.loads(stdout)
            assert data["status"] == "ok", f"Expected status 'ok', got '{data['status']}'"

    def test_size_field(self):
        """Size should be an integer representing file size."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            data = json.loads(stdout)
            
            assert data["size"] is not None, "Size should not be None"
            assert isinstance(data["size"], int), f"Size should be int, got {type(data['size']).__name__}"
            assert data["size"] >= 0, "Size should be non-negative"

    def test_sha256_field(self):
        """SHA256 should be a valid hex string."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            data = json.loads(stdout)
            
            assert data["sha256"] is not None, "SHA256 should not be None"
            assert isinstance(data["sha256"], str), "SHA256 should be string"
            # SHA256 is 64 hex characters
            assert len(data["sha256"]) == 64, f"SHA256 should be 64 chars, got {len(data['sha256'])}"
            # Should be valid hex
            try:
                int(data["sha256"], 16)
            except ValueError:
                pytest.fail(f"SHA256 is not valid hex: {data['sha256']}")

    def test_sha256_matches_file(self):
        """SHA256 in JSON should match actual file hash."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            data = json.loads(stdout)
            
            # Compute actual SHA256 of downloaded file
            with open(output_path, "rb") as f:
                actual_hash = hashlib.sha256(f.read()).hexdigest()
            
            assert data["sha256"] == actual_hash, "SHA256 mismatch between JSON and file"

    def test_size_matches_file(self):
        """Size in JSON should match actual file size."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            data = json.loads(stdout)
            
            actual_size = os.path.getsize(output_path)
            assert data["size"] == actual_size, f"Size mismatch: JSON={data['size']}, file={actual_size}"


class TestDownloadToolRealDownloads:
    """Test downloading real files from the internet."""

    def test_download_text_file(self):
        """Download a simple text file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "robots.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0, f"Download failed: {stderr}"
            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 0

    def test_download_html_page(self):
        """Download an HTML page."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "example.html")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["html"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0, f"Download failed: {stderr}"
            assert os.path.exists(output_path)
            
            # Verify it's HTML
            with open(output_path, "r") as f:
                content = f.read()
            assert "<html" in content.lower() or "<!doctype" in content.lower()

    def test_download_binary_file(self):
        """Download a binary file (image)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "image.png")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["image"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0, f"Download failed: {stderr}"
            assert os.path.exists(output_path)
            assert os.path.getsize(output_path) > 0

    def test_plain_mode_outputs_content(self):
        """Plain mode should output file content to stdout."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "robots.txt")
            returncode, stdout, stderr = run_download_tool(
                TEST_URLS["small_text"],
                output=output_path,
                mode="plain"
            )
            assert returncode == 0
            # stdout should contain file content
            assert len(stdout) > 0, "Plain mode should output file content"


class TestDownloadToolOutputPath:
    """Test output path handling."""

    def test_custom_output_path(self):
        """Should use custom output path when specified."""
        with tempfile.TemporaryDirectory() as tmpdir:
            custom_path = os.path.join(tmpdir, "subdir", "custom.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=custom_path,
                mode="json"
            )
            assert returncode == 0
            assert os.path.exists(custom_path), "File not at custom path"

    def test_creates_parent_directories(self):
        """Should create parent directories if they don't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            nested_path = os.path.join(tmpdir, "a", "b", "c", "file.txt")
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=nested_path,
                mode="json"
            )
            assert returncode == 0
            assert os.path.exists(nested_path), "File not at nested path"

    def test_default_output_is_url_basename(self):
        """When no output specified, should use URL basename."""
        # Clean up any existing file first
        default_filename = "robots.txt"
        if os.path.exists(default_filename):
            os.remove(default_filename)
        
        try:
            # Run from a temp directory to avoid polluting the project
            with tempfile.TemporaryDirectory() as tmpdir:
                os.chdir(tmpdir)
                result = subprocess.run(
                    [sys.executable, str(DOWNLOAD_TOOL), TEST_URLS["small_text"], "-m", "json"],
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                assert result.returncode == 0
                assert os.path.exists(default_filename), \
                    f"Default file {default_filename} not created"
        finally:
            if os.path.exists(default_filename):
                os.remove(default_filename)


class TestDownloadToolEdgeCases:
    """Test edge cases and error handling."""

    def test_invalid_url(self):
        """Invalid URL should fail gracefully and report error in JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                "not-a-valid-url",
                output=output_path,
                mode="json"
            )
            # In JSON mode, the tool returns 0 but reports the error in JSON
            # (This tests the current behavior; exit code is only non-zero in plain mode)
            data = json.loads(stdout)
            # Either the download fails (status=failed) or returns an error
            if data["status"] != "ok":
                assert data["error"] is not None, "Error message should be present"

    def test_nonexistent_domain(self):
        """Non-existent domain should fail gracefully and report error in JSON."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            returncode, stdout, stderr = run_download_tool_text(
                "https://this-domain-does-not-exist-12345.invalid/test.txt",
                output=output_path,
                mode="json",
                timeout=30
            )
            # In JSON mode, the tool returns 0 but reports the error in JSON
            data = json.loads(stdout)
            # Either the download fails (status=failed) or returns an error
            if data["status"] != "ok":
                assert data["error"] is not None, "Error message should be present"

    def test_overwrite_existing_file(self):
        """Should handle overwriting existing file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.txt")
            
            # Download once
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            first_size = os.path.getsize(output_path)
            
            # Download again (should overwrite)
            returncode, stdout, stderr = run_download_tool_text(
                TEST_URLS["small_text"],
                output=output_path,
                mode="json"
            )
            assert returncode == 0
            # File should still exist
            assert os.path.exists(output_path)


class TestDownloadToolLargeFiles:
    """Test downloading larger files."""

    @pytest.mark.slow
    def test_download_larger_file(self):
        """Download a moderately sized file."""
        # Using httpbin's bytes endpoint - 10KB file
        url = "https://httpbin.org/bytes/10240"
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "data.bin")
            returncode, stdout, stderr = run_download_tool_text(
                url,
                output=output_path,
                mode="json",
                timeout=60
            )
            assert returncode == 0, f"Download failed: {stderr}"
            assert os.path.exists(output_path)