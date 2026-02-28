import argparse
import json
import sys
import urllib.parse
import urllib.request
from typing import List, Dict

API_URL = "https://api.duckduckgo.com/"


def fetch_results(query: str, limit: int) -> List[Dict[str, str]]:
    """Fetch search results from DuckDuckGo Instant Answer API.

    Args:
        query: Search query string.
        limit: Maximum number of results to return.

    Returns:
        List of dictionaries with keys ``title``, ``url`` and ``snippet``.
    """
    params = {
        "q": query,
        "format": "json",
        "no_redirect": "1",
        "skip_disambig": "1",
    }
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url) as resp:
        data = json.load(resp)

    results: List[Dict[str, str]] = []
    for topic in data.get("RelatedTopics", []):
        # Some topics contain a nested "Topics" list
        if "Topics" in topic:
            for sub in topic["Topics"]:
                results.append({
                    "title": sub.get("Text", ""),
                    "url": sub.get("FirstURL", ""),
                    "snippet": "",
                })
        else:
            results.append({
                "title": topic.get("Text", ""),
                "url": topic.get("FirstURL", ""),
                "snippet": "",
            })
        if len(results) >= limit:
            break
    return results[:limit]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DuckDuckGo search – return first N results as JSON."
    )
    parser.add_argument("query", help="Search query string")
    parser.add_argument(
        "-n",
        "--num",
        type=int,
        default=10,
        help="Number of results to return (default: 10)",
    )
    args = parser.parse_args()

    results = fetch_results(args.query, args.num)
    json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")

if __name__ == "__main__":
    main()
