#!/usr/bin/env python
"""Test runner script for web-tools.

Usage:
    python run_tests.py              # Run all tests
    python run_tests.py --verbose    # Run with verbose output
    python run_tests.py --slow       # Include slow tests
    python run_tests.py search       # Run only search-tool tests
    python run_tests.py fetch        # Run only fetch-tool tests
    python run_tests.py download     # Run only download-tool tests
"""
import subprocess
import sys
from pathlib import Path


def main():
    """Run the test suite."""
    # Ensure we're in the project root
    project_root = Path(__file__).parent
    
    # Parse arguments
    args = sys.argv[1:]
    pytest_args = ["-v"] if "--verbose" in args or "-v" in args else []
    
    # Remove our custom args
    args = [a for a in args if a not in ["--verbose", "-v"]]
    
    # Check for --slow flag
    if "--slow" in args:
        pytest_args.append("--run-slow")
        args.remove("--slow")
    
    # Determine which tests to run
    if args:
        test_files = []
        for arg in args:
            if arg == "search":
                test_files.append("tests/test_search_tool.py")
            elif arg == "fetch":
                test_files.append("tests/test_fetch_tool.py")
            elif arg == "download":
                test_files.append("tests/test_download_tool.py")
            else:
                print(f"Unknown test module: {arg}")
                print("Valid options: search, fetch, download")
                sys.exit(1)
        pytest_args.extend(test_files)
    else:
        pytest_args.append("tests/")
    
    # Add timeout for hanging tests
    pytest_args.extend(["--timeout=120", "--timeout-method=thread"])
    
    # Run pytest
    print(f"Running: pytest {' '.join(pytest_args)}")
    print("-" * 60)
    result = subprocess.run(
        [sys.executable, "-m", "pytest"] + pytest_args,
        cwd=project_root,
    )
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()