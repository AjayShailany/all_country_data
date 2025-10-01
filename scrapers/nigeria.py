# import requests
# from bs4 import BeautifulSoup
# from utils import process_pdf


# def scrape_nigeria(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n Scraping Nigeria ({base_url}) ...")

#     try:
#         res = requests.get(base_url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f" Failed to fetch Nigeria page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")
#     pdf_links = soup.select("a[href$='.pdf']")

#     for link in pdf_links:
#         process_pdf(link, country_cfg, topic="Guidelines", page_url=base_url)
import re
import requests
from bs4 import BeautifulSoup
from utils import process_pdf

def scrape_nigeria(country_cfg):
    base_url = country_cfg["url"]
    print(f"\n Scraping Nigeria ({base_url}) ...")

    try:
        res = requests.get(base_url, timeout=30)
        res.raise_for_status()
    except Exception as e:
        print(f" Failed to fetch Nigeria page -> {e}")
        return

    soup = BeautifulSoup(res.text, "lxml")
    pdf_links = soup.select("a[href$='.pdf']")

    for link in pdf_links:
        effective_date = None  

        # Try to find date in parent <tr>
        row = link.find_parent("tr")
        if row:
            text = row.get_text(" ", strip=True)
            m = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{4}|\b\w+\s+\d{4})", text)
            if m:
                effective_date = m.group(1)

        # If not found, check sibling text
        if not effective_date:
            sibling_text = link.find_next(string=True)
            if sibling_text:
                m = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{4}|\b\w+\s+\d{4})", sibling_text)
                if m:
                    effective_date = m.group(1)

        print(f" PDF: {link.get('href')} | Effective Date: {effective_date}")

        # Pass effective_date to utils
        process_pdf(
            link,
            country_cfg,
            topic="Guidelines",
            page_url=base_url,
            effective_date=effective_date
        )
