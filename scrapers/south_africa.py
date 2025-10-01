import requests
from bs4 import BeautifulSoup
from utils import process_pdf

def scrape_south_africa(country_cfg):
    base_url = country_cfg["url"]
    print(f"\n Scraping South Africa ({base_url}) ...")

    try:
        res = requests.get(base_url, timeout=30)
        res.raise_for_status()
    except Exception as e:
        print(f" Failed to fetch SA page -> {e}")
        return

    soup = BeautifulSoup(res.text, "lxml")
    pdf_links = soup.select("a[href$='.pdf']")

    for link in pdf_links:
        process_pdf(link, country_cfg, topic="Guidelines", page_url=base_url)
