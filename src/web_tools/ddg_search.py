"""DuckDuckGo HTML search using Selenium.

Scrapes DuckDuckGo HTML search results and returns them as JSON.
This provides full web search results, unlike the Instant Answer API
used by search-tool.
"""
import argparse
import json
import sys
import time
import urllib.parse
from typing import List, Dict

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def build_driver() -> webdriver.Chrome:
    """Create a headless Chrome driver with anti‑automation flags."""
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    )
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)


def parse_results(driver: webdriver.Chrome, limit: int) -> List[Dict[str, str]]:
    """Extract search results from DuckDuckGo HTML page.

    Args:
        driver: Selenium driver that has already loaded the search page.
        limit: Maximum number of results to return.

    Returns:
        List of dictionaries with keys ``title``, ``url`` and ``snippet``.
    """
    results: List[Dict[str, str]] = []
    
    # Wait for results to load
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".result"))
        )
    except Exception:
        return []
    
    # Find all result containers
    result_elements = driver.find_elements(By.CSS_SELECTOR, ".result")
    
    for element in result_elements:
        if len(results) >= limit:
            break
        
        try:
            # Title and URL are in the anchor with class "result__a"
            title_elem = element.find_element(By.CSS_SELECTOR, "a.result__a")
            title = title_elem.text.strip()
            url = title_elem.get_attribute("href")
            
            # DuckDuckGo uses redirect URLs, extract the actual URL
            if url and "uddg=" in url:
                # Extract actual URL from DuckDuckGo redirect
                parsed = urllib.parse.urlparse(url)
                params = urllib.parse.parse_qs(parsed.query)
                if "uddg" in params:
                    url = params["uddg"][0]
            
            # Snippet is in the element with class "result__snippet"
            snippet = ""
            try:
                snippet_elem = element.find_element(By.CSS_SELECTOR, ".result__snippet")
                snippet = snippet_elem.text.strip()
            except Exception:
                pass
            
            if title and url:
                results.append({
                    "title": title,
                    "url": url,
                    "snippet": snippet,
                })
        except Exception:
            continue
    
    return results


def search(query: str, limit: int = 10) -> List[Dict[str, str]]:
    """Perform a DuckDuckGo search and return results.

    Args:
        query: Search query string.
        limit: Maximum number of results to return.

    Returns:
        List of dictionaries with keys ``title``, ``url`` and ``snippet``.
    """
    driver = build_driver()
    try:
        # Build DuckDuckGo HTML search URL
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
        
        driver.get(url)
        # Wait for results to load
        time.sleep(2)
        
        results = parse_results(driver, limit)
    finally:
        driver.quit()
    
    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DuckDuckGo HTML search – scrapes and returns first N results as JSON."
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

    results = search(args.query, args.num)
    json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()