# import requests
# from bs4 import BeautifulSoup
# import re
# from utils import process_pdf

# def scrape_ireland(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n Scraping Ireland ({base_url}) ...")

#     try:
#         res = requests.get(base_url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f" Failed to fetch Ireland page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")
#     pdf_links = soup.select("a[href$='.pdf']")

#     for link in pdf_links:
#         effective_date = None  

#         # 1️ Check parent row for a date
#         row = link.find_parent("tr")
#         if row:
#             text = row.get_text(" ", strip=True)
#             m = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{4}|\b\w+\s+\d{4})", text)
#             if m:
#                 effective_date = m.group(1)

#         # 2️ If not found, check nearby text
#         if not effective_date:
#             sibling_text = link.find_next(string=True)
#             if sibling_text:
#                 m = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{4}|\b\w+\s+\d{4})", sibling_text)
#                 if m:
#                     effective_date = m.group(1)

#         pdf_url = link.get("href")
#         if not pdf_url.startswith("http"):
#             pdf_url = "https://www.hpra.ie" + pdf_url  # absolute URL bana do

#         print(f" PDF: {pdf_url} | Effective Date: {effective_date}")

#         # Pass to utils for saving/downloading
#         process_pdf(
#             pdf_url,
#             country_cfg,
#             topic="Guidelines",
#             page_url=base_url,
#             effective_date=effective_date
#         )
# import requests
# from bs4 import BeautifulSoup
# import re
# from utils import process_pdf

# def scrape_ireland(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n➡️ Scraping Ireland ({base_url}) ...")

#     headers = {"User-Agent": "Mozilla/5.0"}
#     try:
#         res = requests.get(base_url, headers=headers, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch Ireland page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")

#     # Select all <a> tags with PDF in href
#     pdf_links = [a for a in soup.find_all("a", href=True) if ".pdf" in a["href"].lower()]

#     if not pdf_links:
#         print("⚠️ No PDF links found!")
#         return

#     for link in pdf_links:
#         href = link.get("href")
#         if href.startswith("http"):
#             pdf_url = href
#         else:
#             pdf_url = "https://www.hpra.ie" + href

#         # Extract title
#         title = link.get_text(strip=True)

#         # Find effective date near link
#         effective_date = None
#         parent_text = link.find_parent().get_text(" ", strip=True)
#         m = re.search(r"(\d{1,2}/\d{1,2}/\d{4})", parent_text)
#         if m:
#             effective_date = m.group(1)

#         print(f"📄 {title} | {pdf_url} | Effective Date: {effective_date}")

#         # Save via utils
#         process_pdf(
#             pdf_url,
#             country_cfg,
#             topic="Guidelines",
#             page_url=base_url,
#             effective_date=effective_date
#         )
import requests
from bs4 import BeautifulSoup
import re
from utils import process_pdf

def scrape_ireland(country_cfg):
    base_url = country_cfg["url"]
    print(f"\n➡️ Scraping Ireland ({base_url}) ...")

    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        res = requests.get(base_url, headers=headers, timeout=30)
        res.raise_for_status()
    except Exception as e:
        print(f"❌ Failed to fetch Ireland page -> {e}")
        return

    soup = BeautifulSoup(res.text, "lxml")

    # Select all <a> tags with PDF in href
    pdf_links = [a for a in soup.find_all("a", href=True) if ".pdf" in a["href"].lower()]

    if not pdf_links:
        print("⚠️ No PDF links found!")
        return

    for link in pdf_links:
        href = link.get("href")
        if href.startswith("http"):
            pdf_url = href
        else:
            pdf_url = "https://www.hpra.ie" + href

        # Extract title
        title = link.get_text(strip=True)

        # Find effective date near link
        effective_date = None
        parent_text = link.find_parent().get_text(" ", strip=True)
        m = re.search(r"(\d{1,2}/\d{1,2}/\d{4})", parent_text)
        if m:
            effective_date = m.group(1)

        print(f"📄 {title} | {pdf_url} | Effective Date: {effective_date}")

        # ✅ Pass link (not pdf_url string) to process_pdf
        process_pdf(
            link,
            country_cfg,
            topic="Guidelines",
            page_url=base_url,
            effective_date=effective_date
        )
