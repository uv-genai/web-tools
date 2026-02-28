import argparse
import json
import sys
import time
from typing import List, Dict, Any

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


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


def extract_structure(html: str) -> Dict[str, Any]:
    """Parse HTML with BeautifulSoup and return a JSON‑friendly structure.

    The structure contains:
      - title: page title
      - headings: list of {level: int, text: str}
      - tables: list of {headers: [str], rows: [[str]]}
      - links: list of {text: str, href: str}
    """
    soup = BeautifulSoup(html, "lxml")
    # Title
    title = soup.title.string.strip() if soup.title and soup.title.string else ""

    # Headings (h1‑h6)
    headings: List[Dict[str, Any]] = []
    for level in range(1, 7):
        for tag in soup.find_all(f"h{level}"):
            text = tag.get_text(separator=" ", strip=True)
            if text:
                headings.append({"level": level, "text": text})

    # Tables
    tables: List[Dict[str, Any]] = []
    for tbl in soup.find_all("table"):
        # Try to extract header row
        headers = []
        header_row = tbl.find("tr")
        if header_row:
            for th in header_row.find_all(["th", "td"]):
                headers.append(th.get_text(separator=" ", strip=True))
        rows: List[List[str]] = []
        for tr in tbl.find_all("tr")[1:]:  # skip first row if it was header
            row = [td.get_text(separator=" ", strip=True) for td in tr.find_all("td")]
            if row:
                rows.append(row)
        tables.append({"headers": headers, "rows": rows})

    # Links
    links: List[Dict[str, str]] = []
    for a in soup.find_all("a", href=True):
        link_text = a.get_text(separator=" ", strip=True)
        href = a["href"]
        links.append({"text": link_text, "href": href})

    return {"title": title, "headings": headings, "tables": tables, "links": links}


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch a web page and output either raw HTML or a structured JSON representation.")
    parser.add_argument("url", help="URL of the page to fetch")
    parser.add_argument(
        "-m",
        "--mode",
        choices=["plain", "json"],
        default="plain",
        help="Output mode: plain HTML or JSON (default: plain)",
    )
    args = parser.parse_args()

    driver = build_driver()
    try:
        driver.get(args.url)
        # Give the page a moment to load dynamic content
        time.sleep(3)
        html = driver.page_source
    finally:
        driver.quit()

    if args.mode == "plain":
        sys.stdout.write(html)
    else:  # json mode
        structured = extract_structure(html)
        json.dump(structured, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
