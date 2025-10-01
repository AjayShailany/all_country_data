# import requests
# from bs4 import BeautifulSoup
# from utils import process_pdf

# def scrape_canada(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n🌍 Scraping Canada ({base_url}) ...")

#     try:
#         res = requests.get(base_url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch Canada page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")

#     # catch links inside the content area
#     links = soup.select("a[href]")

#     if not links:
#         print("⚠️ No links found on this page!")
#         return

#     for link in links:
#         href = link.get("href")
#         text = link.get_text(strip=True)

#         if not href:
#             continue

#         # normalize absolute link
#         if href.startswith("/"):
#             href = "https://www.canada.ca" + href

#         # process only PDFs or guidance docs
#         if href.lower().endswith(".pdf"):
#             process_pdf(link, country_cfg, topic="Medical Devices Guidance Documents", page_url=base_url)
#         else:
#             print(f"ℹ️ Skipped non-PDF link: {text} -> {href}")
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from utils import process_pdf
# from fpdf import FPDF, HTMLMixin

# # ================= HTML TO PDF =================
# class PDF(FPDF, HTMLMixin):
#     pass

# def sanitize_filename(filename):
#     """Remove invalid characters for filenames."""
#     return re.sub(r'[\\/:"*?<>|]+', "_", filename)

# def html_to_pdf(url, filename, save_dir="downloads/canada"):
#     """
#     Fetch HTML page and save as PDF using fpdf2.
#     - Ignores <img> tags (SVGs)
#     - Supports Unicode characters
#     """
#     try:
#         res = requests.get(url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch HTML page {url} -> {e}")
#         return

#     # Parse HTML and remove images (SVGs cause errors)
#     soup = BeautifulSoup(res.text, "lxml")
#     for img in soup.find_all("img"):
#         img.decompose()  # remove <img> tags

#     html_text = str(soup)

#     os.makedirs(save_dir, exist_ok=True)
#     safe_name = sanitize_filename(filename)
#     output_path = os.path.join(save_dir, f"{safe_name}.pdf")

#     pdf = PDF()
#     pdf.add_page()

#     # ===== Use a Unicode TrueType font =====
#     font_path = "DejaVuSans.ttf"  # put this .ttf file in your project folder
#     if not os.path.exists(font_path):
#         print(f"❌ Font file not found: {font_path}")
#         return

#     pdf.add_font("DejaVu", "", font_path, uni=True)
#     pdf.set_font("DejaVu", size=12)

#     pdf.write_html(html_text)
#     pdf.output(output_path)

#     print(f" Saved PDF: {output_path}")

# # ================= CANADA SCRAPER =================
# def scrape_canada(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n Scraping Canada ({base_url}) ...")

#     try:
#         res = requests.get(base_url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f" Failed to fetch Canada page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")

#     # catch links inside the content area
#     links = soup.select("a[href]")

#     if not links:
#         print("⚠️ No links found on this page!")
#         return

#     for link in links:
#         href = link.get("href")
#         text = link.get_text(strip=True)

#         if not href:
#             continue

#         # normalize absolute link
#         if href.startswith("/"):
#             href = "https://www.canada.ca" + href

#         # process PDFs
#         if href.lower().endswith(".pdf"):
#             process_pdf(link, country_cfg, topic="Medical Devices Guidance Documents", page_url=base_url)

#         # process HTML pages
#         elif href.startswith("http"):
#             print(f" Converting HTML to PDF: {text} -> {href}")
#             html_to_pdf(href, text)

#         else:
#             print(f"ℹ Skipped non-HTTP link: {text} -> {href}")

# canada.py
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from utils import process_pdf
# from fpdf import FPDF, HTMLMixin
# def scrape_canada(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n🌍 Scraping Canada ({base_url}) ...")

#     try:
#         res = requests.get(base_url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch Canada page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")
#     links = soup.select("a[href]")

#     if not links:
#         print("⚠️ No links found on this page!")
#         return

#     for link in links:
#         href = link.get("href")
#         if not href: continue

#         # normalize absolute link
#         if href.startswith("/"):
#             href = "https://www.canada.ca" + href

#         text = link.get_text(strip=True) or href

#         # Only process HTTP links
#         if href.startswith("http"):
#             process_pdf(link, country_cfg, topic="Medical Devices Guidance Documents", page_url=base_url)
#         else:
#             print(f"ℹ Skipped non-HTTP link: {text} -> {href}")
# import os
# import requests
# from bs4 import BeautifulSoup
# from utils import process_pdf
# from fpdf import FPDF, HTMLMixin  

# def scrape_canada(country_cfg):
    
#     base_url = country_cfg["url"]
#     print(f"\n Scraping Canada ({base_url}) ...")

#     try:
#         res = requests.get(base_url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f" Failed to fetch Canada page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")
#     links = soup.select("a[href]")

#     if not links:
#         print(" No links found on this page!")
#         return

#     for link in links:
#         href = link.get("href")
#         if not href:
#             continue

#         # Normalize absolute URL
#         if href.startswith("/"):
#             href = "https://www.canada.ca" + href

#         text = link.get_text(strip=True) or href

#         # Process only HTTP links
#         if href.startswith("http"):
#             process_pdf(
#                 link,
#                 country_cfg,
#                 topic="Medical Devices Guidance Documents",
#                 page_url=base_url
#             )
#         else:
#             print(f"ℹ Skipped non-HTTP link: {text} -> {href}")
import os
import requests
from bs4 import BeautifulSoup
from utils import process_pdf
from fpdf import FPDF, HTMLMixin  

def scrape_canada(country_cfg):
    
    base_url = country_cfg["url"]
    print(f"\n Scraping Canada Medical Devices Guidance Documents ({base_url}) ...")

    try:
        res = requests.get(base_url, timeout=30)
        res.raise_for_status()
    except Exception as e:
        print(f" Failed to fetch Canada page -> {e}")
        return

    soup = BeautifulSoup(res.text, "lxml")
    links = soup.select("a[href]")

    if not links:
        print(" No links found on this page!")
        return

    for link in links:
        href = link.get("href")
        if not href:
            continue

        # Normalize absolute URL
        if href.startswith("/"):
            href = "https://www.canada.ca" + href

        text = link.get_text(strip=True) or href
        text_lower = text.lower()
        href_lower = href.lower()

        # Filter: Only process Medical Devices Guidance Documents
        if ("medical-device" in href_lower) or ("guidance" in text_lower):
            if href.startswith("http"):
                process_pdf(
                    link,
                    country_cfg,
                    topic="Medical Devices Guidance Documents",
                    page_url=base_url
                )
                print(f" Downloading PDF -> {text}")
            else:
                print(f"ℹ Skipped non-HTTP link: {text} -> {href}")
        else:
            print(f"ℹ Skipped non-relevant link: {text} -> {href}")
