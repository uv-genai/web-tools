import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

try:
    import requests
except Exception:  # pragma: no cover – requests is optional
    requests = None


def _sha256_of_file(path: Path) -> str:
    """Return the SHA‑256 hex digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _run_wget(url: str, dest: Path) -> int:
    """Run wget with a deterministic set of flags. Returns the exit code."""
    # -q  : quiet (no progress bar)
    # -O  : write to the given file
    # --no-clobber : don't overwrite existing files (return error code 1)
    # --show-progress : optional – uncomment if you want a progress bar
    cmd = [
        "wget",
        "-q",
        "--no-clobber",
        "-O",
        str(dest),
        url,
    ]
    return subprocess.call(cmd)


def _download_with_requests(url: str, dest: Path) -> bool:
    """Fallback downloader using the requests library."""
    if requests is None:
        raise RuntimeError("requests library not available and wget not found")
    resp = requests.get(url, stream=True, timeout=30)
    resp.raise_for_status()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
    return True


def download(url: str, dest: Path) -> dict:
    """Download a single URL to *dest* and return a result dict."""
    result = {
        "url": url,
        "dest": str(dest),
        "status": "failed",
        "size": None,
        "sha256": None,
        "error": None,
    }

    # Ensure parent directory exists
    dest.parent.mkdir(parents=True, exist_ok=True)

    # Try wget first
    wget_path = shutil.which("wget")
    try:
        if wget_path:
            rc = _run_wget(url, dest)
            if rc != 0:
                raise RuntimeError(f"wget exited with code {rc}")
        else:
            # Fallback to requests
            _download_with_requests(url, dest)

        # If we get here the file exists
        if dest.is_file():
            result["size"] = dest.stat().st_size
            result["sha256"] = _sha256_of_file(dest)
            result["status"] = "ok"
    except Exception as exc:  # pragma: no cover – defensive
        result["error"] = str(exc)

    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download a single file (plain or JSON summary)."
    )
    parser.add_argument("url", help="URL of the file to download")
    parser.add_argument(
        "-o",
        "--output",
        help="Destination file path (default: basename of URL in current dir)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["plain", "json"],
        default="plain",
        help="Output mode – plain (default) or JSON summary",
    )
    args = parser.parse_args()

    # Resolve destination
    if args.output:
        dest_path = Path(args.output)
    else:
        # Use the URL's path component as filename; fallback to a generic name if empty
        parsed = urlparse(args.url)
        name = Path(parsed.path).name or "downloaded_file"
        dest_path = Path(name)

    result = download(args.url, dest_path)

    if args.mode == "plain":
        # Just print the file to stdout (useful for pipelines) – we keep it simple
        if result["status"] == "ok":
            # Write the file content to stdout (binary safe)
            sys.stdout.buffer.write(dest_path.read_bytes())
        else:
            sys.stderr.write(f"Error: {result['error']}\n")
            sys.exit(1)
    else:  # json mode
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
