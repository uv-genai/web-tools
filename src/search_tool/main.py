import argparse
import json
import sys
import time
from typing import List, Dict

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def build_driver() -> webdriver.Chrome:
    """Create a headless Chrome driver.

    Returns:
        webdriver.Chrome: Configured Selenium Chrome driver.
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")  # Chrome 109+ headless mode
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # optional: set a user-agent to avoid detection
    chrome_options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    )
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    from selenium.webdriver.chrome.service import Service
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    return driver


def parse_results(driver: webdriver.Chrome, limit: int) -> List[Dict[str, str]]:
    """Extract search result entries from a Google results page.

    Args:
        driver: Selenium driver that has already loaded the search page.
        limit: Maximum number of results to return.

    Returns:
        List of dictionaries with keys ``title``, ``url`` and ``snippet``.
    """
    # Wait until result blocks are present
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.g"))
        )
    except Exception:
        return []

    results: List[Dict[str, str]] = []
    entries = driver.find_elements(By.CSS_SELECTOR, "div.g")
    for entry in entries:
        if len(results) >= limit:
            break
        # Title is usually inside an <h3>
        try:
            title_el = entry.find_element(By.TAG_NAME, "h3")
            title = title_el.text
        except Exception:
            continue
        # URL is the href of the first <a> inside the entry
        try:
            link_el = entry.find_element(By.TAG_NAME, "a")
            url = link_el.get_attribute("href")
        except Exception:
            url = ""
        # Snippet may be in a <span> with class "aCOpRe" or a <div> with class "IsZvec"
        snippet = ""
        try:
            snippet_el = entry.find_element(By.CSS_SELECTOR, "span.aCOpRe")
            snippet = snippet_el.text
        except Exception:
            try:
                snippet_el = entry.find_element(By.CSS_SELECTOR, "div.IsZvec")
                snippet = snippet_el.text
            except Exception:
                snippet = ""
        results.append({"title": title, "url": url, "snippet": snippet})
    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Perform a Google search using Selenium headless and output the first N results as JSON."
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

    driver = build_driver()
    try:
        # Encode query for URL
        from urllib.parse import quote_plus
        q = quote_plus(args.query)
        url = f"https://duckduckgo.com/html/?q={q}"
        driver.get(url)
        # Slight pause to let dynamic content settle
        time.sleep(3)
        # DuckDuckGo HTML results parsing (fallback if Google blocks)
        entries = driver.find_elements(By.CSS_SELECTOR, "a.result__a")
        results = []
        for entry in entries[:args.num]:
            title = entry.text
            link = entry.get_attribute('href')
            # snippet may be a sibling element with class result__snippet
            try:
                snippet = entry.find_element(By.XPATH, "following-sibling::a[@class='result__snippet']").text
            except Exception:
                snippet = ""
            results.append({"title": title, "url": link, "snippet": snippet})
    finally:
        driver.quit()

    json.dump(results, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")

if __name__ == "__main__":
    main()
