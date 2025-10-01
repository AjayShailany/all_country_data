# import requests
# from bs4 import BeautifulSoup
# from utils import process_pdf
# def scrape_saudi(country_cfg):
#     base_url = country_cfg["url"]
#     pages = country_cfg.get("pages", 1)

#     for page_num in range(1, pages + 1):
#         url = f"{base_url}&page={page_num}"
#         print(f"\n Scraping Saudi ({page_num}) -> {url}")

#         try:
#             res = requests.get(url, timeout=30)
#             res.raise_for_status()
#         except Exception as e:
#             print(f" Failed to fetch Saudi page -> {e}")
#             continue

#         soup = BeautifulSoup(res.text, "lxml")
#         pdf_links = soup.select("a[href$='.pdf']")

#         for link in pdf_links:
#             process_pdf(link, country_cfg, topic="Guidelines", page_url=url)
import requests
from bs4 import BeautifulSoup
from utils import process_pdf, extract_effective_date  # import extract_effective_date

def scrape_saudi(country_cfg):
    base_url = country_cfg["url"]
    pages = country_cfg.get("pages", 1)

    for page_num in range(1, pages + 1):
        url = f"{base_url}&page={page_num}"
        print(f"\nScraping Saudi ({page_num}) -> {url}")

        try:
            res = requests.get(url, timeout=30)
            res.raise_for_status()
        except Exception as e:
            print(f"Failed to fetch Saudi page -> {e}")
            continue

        soup = BeautifulSoup(res.text, "lxml")
        pdf_links = soup.select("a[href$='.pdf']")

        for link in pdf_links:
            # Extract effective date from link text (if exists)
            effective_date = extract_effective_date(link.get_text(strip=True))

            # Pass the effective_date to process_pdf
            process_pdf(link, country_cfg, topic="Guidelines", page_url=url, effective_date=effective_date)
