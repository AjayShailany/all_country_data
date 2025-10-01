
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from hashlib import md5
# from datetime import datetime
# from urllib.parse import unquote, urljoin
# from fpdf import FPDF, HTMLMixin
# from db import run_query
# from config import DOWNLOAD_DIR


# os.makedirs(DOWNLOAD_DIR, exist_ok=True)


# def safe_filename(url):
#     """Generate safe filename from URL."""
#     name = unquote(url.split("/")[-1])
#     return re.sub(r'[\\/:"*?<>|]+', "_", name)

# def save_metadata(metadata):
#     """Insert metadata into MySQL."""
#     # Convert boolean to int and datetime to string
#     metadata["in_elastic"] = int(metadata["in_elastic"])
#     metadata["create_date"] = metadata["create_date"].strftime("%Y-%m-%d %H:%M:%S")
#     metadata["modified_date"] = metadata["modified_date"].strftime("%Y-%m-%d %H:%M:%S")

#     insert_query = """
#     INSERT INTO guidelines_all (
#         country, docket_id, doc_id, doc_hash, document_type, agency_id, reference,
#         title, url, abstract, program_id, publish_date, modifyDate,
#         effective_date, doc_format, s3_country_folder, aws_bucket,
#         aws_key, s3_link_url, in_elastic, create_date, modified_date
#     )
#     VALUES (
#         %(country)s, %(docket_id)s, %(doc_id)s, %(doc_hash)s, %(document_type)s, %(agency_id)s, %(reference)s,
#         %(title)s, %(url)s, %(abstract)s, %(program_id)s, %(publish_date)s, %(modifyDate)s,
#         %(effective_date)s, %(doc_format)s, %(s3_country_folder)s, %(aws_bucket)s,
#         %(aws_key)s, %(s3_link_url)s, %(in_elastic)s, %(create_date)s, %(modified_date)s
#     )
#     """
#     row_id = run_query(insert_query, metadata)
#     if row_id:
#         print(f" Metadata saved! ID: {row_id}")
#     else:
#         print("❌ Failed to save metadata.")

# # ================= PROCESS PDF / HTML =================
# def process_pdf(link, country_cfg, topic, page_url):
#     """Download PDF or convert HTML page to PDF, save locally, and store metadata."""
#     file_url = urljoin(page_url, link.get("href"))
#     file_name = safe_filename(file_url)
#     local_path = os.path.join(DOWNLOAD_DIR, file_name)
#     title = link.get_text(strip=True) or file_name

#     # Skip if already downloaded or in DB
#     if os.path.exists(local_path):
#         print(f" Skipped {file_name} (already downloaded)")
#         return
#     existing = run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,))
#     if existing:
#         print(f" Skipped {file_name} (already in DB)")
#         return

#     try:
#         # -------- PDF File --------
#         if file_url.lower().endswith(".pdf"):
#             print(f" Downloading PDF -> {file_name}")
#             file_data = requests.get(file_url, timeout=30).content
#             with open(local_path, "wb") as f:
#                 f.write(file_data)

#         # -------- HTML File --------
#         else:
#             print(f" Converting HTML -> PDF -> {file_name}")
#             res = requests.get(file_url, timeout=30)
#             soup = BeautifulSoup(res.text, "lxml")

#             # Remove <img> tags (SVGs crash FPDF)
#             for img in soup.find_all("img"):
#                 img.decompose()
#             html_text = str(soup)

#             class PDF(FPDF, HTMLMixin): pass
#             pdf = PDF()
#             pdf.add_page()

#             font_path = "DejaVuSans.ttf"
#             if not os.path.exists(font_path):
#                 print(f" Font file not found: {font_path}")
#                 return
#             pdf.add_font("DejaVu", "", font_path, uni=True)
#             pdf.set_font("DejaVu", size=12)
#             pdf.write_html(html_text)
#             pdf.output(local_path)

#             with open(local_path, "rb") as f:
#                 file_data = f.read()

#         create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#         modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))

#         metadata = {
#             "country": country_cfg["country"],
#             "docket_id": country_cfg.get("docket_id", ""),
#             "doc_id": file_name,
#             "doc_hash": md5(file_data).hexdigest(),
#             "document_type": country_cfg.get("document_type", ""),
#             "agency_id": country_cfg.get("agency_id", ""),
#             "reference": topic,
#             "title": title,
#             "url": file_url,
#             "abstract": None,
#             "program_id": None,
#             "publish_date": None,
#             "modifyDate": None,
#             "effective_date": None,
#             "doc_format": "PDF",
#             "s3_country_folder": country_cfg["country"].upper(),
#             "aws_bucket": None,
#             "aws_key": None,
#             "s3_link_url": None,
#             "in_elastic": False,
#             "create_date": create_date,
#             "modified_date": modified_date
#         }

#         save_metadata(metadata)
#         print(f"⬇️ Downloaded & processed {file_name}")

#     except Exception as e:
#         print(f"❌ Failed {file_url} -> {e}")
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from hashlib import md5
# from datetime import datetime
# from urllib.parse import unquote, urljoin
# from fpdf import FPDF, HTMLMixin
# from db import run_query
# from config import DOWNLOAD_DIR

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# # ================= SAFE FILENAME =================
# def safe_filename(url):
#     """Generate safe filename from URL."""
#     name = unquote(url.split("/")[-1])
#     return re.sub(r'[\\/:"*?<>|]+', "_", name)

# # ================= SAVE METADATA =================
# def save_metadata(metadata):
#     """Insert metadata into MySQL."""
#     metadata["in_elastic"] = int(metadata["in_elastic"])
#     metadata["create_date"] = metadata["create_date"].strftime("%Y-%m-%d %H:%M:%S")
#     metadata["modified_date"] = metadata["modified_date"].strftime("%Y-%m-%d %H:%M:%S")

#     insert_query = """
#     INSERT INTO guidelines_all (
#         country, docket_id, doc_id, doc_hash, document_type, agency_id, reference,
#         title, url, abstract, program_id, publish_date, modifyDate,
#         effective_date, doc_format, s3_country_folder, aws_bucket,
#         aws_key, s3_link_url, in_elastic, create_date, modified_date
#     )
#     VALUES (
#         %(country)s, %(docket_id)s, %(doc_id)s, %(doc_hash)s, %(document_type)s, %(agency_id)s, %(reference)s,
#         %(title)s, %(url)s, %(abstract)s, %(program_id)s, %(publish_date)s, %(modifyDate)s,
#         %(effective_date)s, %(doc_format)s, %(s3_country_folder)s, %(aws_bucket)s,
#         %(aws_key)s, %(s3_link_url)s, %(in_elastic)s, %(create_date)s, %(modified_date)s
#     )
#     """
#     row_id = run_query(insert_query, metadata)
#     if row_id:
#         print(f"✅ Metadata saved! ID: {row_id}")
#     else:
#         print("❌ Failed to save metadata.")

# # ================= PROCESS PDF / HTML =================
# def process_pdf(link, country_cfg, topic, page_url, effective_date=None):
#     """Download PDF or convert HTML page to PDF, save locally, and store metadata."""
#     file_url = urljoin(page_url, link.get("href"))
#     file_name = safe_filename(file_url)
#     local_path = os.path.join(DOWNLOAD_DIR, file_name)
#     title = link.get_text(strip=True) or file_name

#     # Skip if already downloaded or in DB
#     if os.path.exists(local_path):
#         print(f"⏩ Skipped {file_name} (already downloaded)")
#         return
#     existing = run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,))
#     if existing:
#         print(f"⏩ Skipped {file_name} (already in DB)")
#         return

#     try:
#         # -------- PDF File --------
#         if file_url.lower().endswith(".pdf"):
#             print(f"⬇️ Downloading PDF -> {file_name}")
#             file_data = requests.get(file_url, timeout=30).content
#             with open(local_path, "wb") as f:
#                 f.write(file_data)

#         # -------- HTML File --------
#         else:
#             print(f"📝 Converting HTML -> PDF -> {file_name}")
#             res = requests.get(file_url, timeout=30)
#             soup = BeautifulSoup(res.text, "lxml")

#             for img in soup.find_all("img"):
#                 img.decompose()
#             html_text = str(soup)

#             class PDF(FPDF, HTMLMixin): pass
#             pdf = PDF()
#             pdf.add_page()

#             font_path = "DejaVuSans.ttf"
#             if not os.path.exists(font_path):
#                 print(f"⚠️ Font file not found: {font_path}")
#                 return
#             pdf.add_font("DejaVu", "", font_path, uni=True)
#             pdf.set_font("DejaVu", size=12)
#             pdf.write_html(html_text)
#             pdf.output(local_path)

#             with open(local_path, "rb") as f:
#                 file_data = f.read()

#         create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#         modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))

#         metadata = {
#             "country": country_cfg["country"],
#             "docket_id": country_cfg.get("docket_id", ""),
#             "doc_id": file_name,
#             "doc_hash": md5(file_data).hexdigest(),
#             "document_type": country_cfg.get("document_type", "Guideline"),
#             "agency_id": country_cfg.get("agency_id", ""),
#             "reference": topic,
#             "title": title,
#             "url": file_url,
#             "abstract": None,
#             "program_id": None,
#             "publish_date": None,
#             "modifyDate": None,
#             "effective_date": effective_date,  
#             "doc_format": "PDF",
#             "s3_country_folder": country_cfg["country"].upper(),
#             "aws_bucket": None,
#             "aws_key": None,
#             "s3_link_url": None,
#             "in_elastic": False,
#             "create_date": create_date,
#             "modified_date": modified_date
#         }

#         save_metadata(metadata)
#         print(f"✅ Processed {file_name} | Effective Date: {effective_date}")

#     except Exception as e:
#         print(f"❌ Failed {file_url} -> {e}")
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from hashlib import md5
# from datetime import datetime
# from urllib.parse import unquote, urljoin
# from fpdf import FPDF, HTMLMixin

# from db import run_query
# from config import DOWNLOAD_DIR, COUNTRIES  # Make sure COUNTRIES is in config

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# # ================= SAFE FILENAME =================
# def safe_filename(url):
#     """Generate safe filename from URL."""
#     name = unquote(url.split("/")[-1])
#     return re.sub(r'[\\/:"*?<>|]+', "_", name)

# # ================= EXTRACT EFFECTIVE DATE =================
# def extract_effective_date(text):
#     """Extract YYYY-MM-DD date from text if exists"""
#     match = re.search(r'(\d{4}-\d{2}-\d{2})', text)
#     if match:
#         return match.group(1)
#     return None

# # ================= SAVE METADATA =================
# def save_metadata(metadata):
#     """Insert metadata into MySQL."""
#     metadata["in_elastic"] = int(metadata["in_elastic"])
#     metadata["create_date"] = metadata["create_date"].strftime("%Y-%m-%d %H:%M:%S")
#     metadata["modified_date"] = metadata["modified_date"].strftime("%Y-%m-%d %H:%M:%S")

#     insert_query = """
#     INSERT INTO guidelines_all (
#         country, docket_id, doc_id, doc_hash, document_type, agency_id, reference,
#         title, url, abstract, program_id, publish_date, modifyDate,
#         effective_date, doc_format, s3_country_folder, aws_bucket,
#         aws_key, s3_link_url, in_elastic, create_date, modified_date
#     )
#     VALUES (
#         %(country)s, %(docket_id)s, %(doc_id)s, %(doc_hash)s, %(document_type)s, %(agency_id)s, %(reference)s,
#         %(title)s, %(url)s, %(abstract)s, %(program_id)s, %(publish_date)s, %(modifyDate)s,
#         %(effective_date)s, %(doc_format)s, %(s3_country_folder)s, %(aws_bucket)s,
#         %(aws_key)s, %(s3_link_url)s, %(in_elastic)s, %(create_date)s, %(modified_date)s
#     )
#     """
#     row_id = run_query(insert_query, metadata)
#     if row_id:
#         print(f"✅ Metadata saved! ID: {row_id}")
#     else:
#         print("❌ Failed to save metadata.")

# # ================= PROCESS PDF / HTML =================
# def process_pdf(link, country_cfg, topic, page_url, effective_date=None):
#     """Download PDF or convert HTML page to PDF, save locally, and store metadata."""
#     file_url = urljoin(page_url, link.get("href"))
#     file_name = safe_filename(file_url)
#     title = link.get_text(strip=True) or file_name

#     # Extract effective date from title if not provided
#     if not effective_date:
#         effective_date = extract_effective_date(title)

#     local_path = os.path.join(DOWNLOAD_DIR, file_name)

#     # Skip if already downloaded or in DB
#     if os.path.exists(local_path):
#         print(f"⏩ Skipped {file_name} (already downloaded)")
#         return
#     existing = run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,))
#     if existing:
#         print(f"⏩ Skipped {file_name} (already in DB)")
#         return

#     try:
#         # -------- PDF File --------
#         if file_url.lower().endswith(".pdf"):
#             print(f"⬇️ Downloading PDF -> {file_name}")
#             file_data = requests.get(file_url, timeout=30).content
#             with open(local_path, "wb") as f:
#                 f.write(file_data)

#         # -------- HTML File --------
#         else:
#             print(f"📝 Converting HTML -> PDF -> {file_name}")
#             res = requests.get(file_url, timeout=30)
#             soup = BeautifulSoup(res.text, "lxml")

#             for img in soup.find_all("img"):
#                 img.decompose()
#             html_text = str(soup)

#             class PDF(FPDF, HTMLMixin): pass
#             pdf = PDF()
#             pdf.add_page()

#             font_path = "DejaVuSans.ttf"
#             if not os.path.exists(font_path):
#                 print(f"⚠️ Font file not found: {font_path}")
#                 return
#             pdf.add_font("DejaVu", "", font_path, uni=True)
#             pdf.set_font("DejaVu", size=12)
#             pdf.write_html(html_text)
#             pdf.output(local_path)

#             with open(local_path, "rb") as f:
#                 file_data = f.read()

#         create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#         modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))

#         metadata = {
#             "country": country_cfg["country"],
#             "docket_id": country_cfg.get("docket_id", ""),
#             "doc_id": file_name,
#             "doc_hash": md5(file_data).hexdigest(),
#             "document_type": country_cfg.get("document_type", "Guideline"),
#             "agency_id": country_cfg.get("agency_id", ""),
#             "reference": topic,
#             "title": title,
#             "url": file_url,
#             "abstract": None,
#             "program_id": None,
#             "publish_date": None,
#             "modifyDate": None,
#             "effective_date": effective_date,  
#             "doc_format": "PDF",
#             "s3_country_folder": country_cfg["country"].upper(),
#             "aws_bucket": None,
#             "aws_key": None,
#             "s3_link_url": None,
#             "in_elastic": False,
#             "create_date": create_date,
#             "modified_date": modified_date
#         }

#         save_metadata(metadata)
#         print(f"✅ Processed {file_name} | Effective Date: {effective_date}")

#     except Exception as e:
#         print(f"❌ Failed {file_url} -> {e}")

# # ================= SCRAPE ALL COUNTRIES =================
# def scrape_all_countries():
#     """Loop through all countries and process PDFs/HTML."""
#     for country_cfg in COUNTRIES:
#         base_url = country_cfg["base_url"]
#         print(f"\n🌍 Scraping {country_cfg['country']} ({base_url}) ...")
#         try:
#             res = requests.get(base_url, timeout=30)
#             soup = BeautifulSoup(res.text, "lxml")

#             # Find all links to PDF/HTML
#             for link in soup.select("a[href]"):
#                 href = link.get("href")
#                 if href.lower().endswith((".pdf", ".html")):
#                     process_pdf(link, country_cfg, topic="General", page_url=base_url)

#         except Exception as e:
#             print(f"❌ Failed to scrape {country_cfg['country']} -> {e}")
import os
import re
import requests
from bs4 import BeautifulSoup
from hashlib import md5
from datetime import datetime
from urllib.parse import unquote, urljoin

from db import run_query
from config import DOWNLOAD_DIR, COUNTRIES  # Make sure COUNTRIES is in config

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# ================= SAFE FILENAME =================
def safe_filename(url):
    """Generate safe filename from URL."""
    name = unquote(url.split("/")[-1])
    return re.sub(r'[\\/:"*?<>|]+', "_", name)

# ================= EXTRACT EFFECTIVE DATE =================
def extract_effective_date(text):
    """Extract YYYY-MM-DD date from text if exists"""
    match = re.search(r'(\d{4}-\d{2}-\d{2})', text)
    if match:
        return match.group(1)
    return None

# ================= SAVE METADATA =================
def save_metadata(metadata):
    """Insert metadata into MySQL."""
    metadata["in_elastic"] = int(metadata["in_elastic"])
    metadata["create_date"] = metadata["create_date"].strftime("%Y-%m-%d %H:%M:%S")
    metadata["modified_date"] = metadata["modified_date"].strftime("%Y-%m-%d %H:%M:%S")

    insert_query = """
    INSERT INTO guidelines_all (
        country, docket_id, doc_id, doc_hash, document_type, agency_id, reference,
        title, url, abstract, program_id, publish_date, modifyDate,
        effective_date, doc_format, s3_country_folder, aws_bucket,
        aws_key, s3_link_url, in_elastic, create_date, modified_date
    )
    VALUES (
        %(country)s, %(docket_id)s, %(doc_id)s, %(doc_hash)s, %(document_type)s, %(agency_id)s, %(reference)s,
        %(title)s, %(url)s, %(abstract)s, %(program_id)s, %(publish_date)s, %(modifyDate)s,
        %(effective_date)s, %(doc_format)s, %(s3_country_folder)s, %(aws_bucket)s,
        %(aws_key)s, %(s3_link_url)s, %(in_elastic)s, %(create_date)s, %(modified_date)s
    )
    """
    row_id = run_query(insert_query, metadata)
    if row_id:
        print(f"✅ Metadata saved! ID: {row_id}")
    else:
        print("❌ Failed to save metadata.")

# ================= PROCESS PDF =================
def process_pdf(link, country_cfg, topic, page_url, effective_date=None):
    """Download PDF, save locally, and store metadata."""
    file_url = urljoin(page_url, link.get("href"))
    file_name = safe_filename(file_url)
    title = link.get_text(strip=True) or file_name

    # Extract effective date from title if not provided
    if not effective_date:
        effective_date = extract_effective_date(title)

    local_path = os.path.join(DOWNLOAD_DIR, file_name)

    # Skip if already downloaded or in DB
    if os.path.exists(local_path):
        print(f"⏩ Skipped {file_name} (already downloaded)")
        return
    existing = run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,))
    if existing:
        print(f"⏩ Skipped {file_name} (already in DB)")
        return

    try:
        print(f"⬇ Downloading PDF -> {file_name}")
        file_data = requests.get(file_url, timeout=30).content
        with open(local_path, "wb") as f:
            f.write(file_data)

        create_date = datetime.fromtimestamp(os.path.getctime(local_path))
        modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))

        metadata = {
            "country": country_cfg["country"],
            "docket_id": country_cfg.get("docket_id", ""),
            "doc_id": file_name,
            "doc_hash": md5(file_data).hexdigest(),
            "document_type": country_cfg.get("document_type", "Guideline"),
            "agency_id": country_cfg.get("agency_id", ""),
            "reference": topic,
            "title": title,
            "url": file_url,
            "abstract": None,
            "program_id": None,
            "publish_date": None,
            "modifyDate": None,
            "effective_date": effective_date,  
            "doc_format": "PDF",
            "s3_country_folder": country_cfg["country"].upper(),
            "aws_bucket": None,
            "aws_key": None,
            "s3_link_url": None,
            "in_elastic": False,
            "create_date": create_date,
            "modified_date": modified_date
        }

        save_metadata(metadata)
        print(f"✅ Processed {file_name} | Effective Date: {effective_date}")

    except Exception as e:
        print(f"❌ Failed {file_url} -> {e}")

# # ================= SCRAPE ALL COUNTRIES =================
# def scrape_all_countries():
#     """Loop through all countries and process PDFs."""
#     for country_cfg in COUNTRIES:
#         base_url = country_cfg["base_url"]
#         print(f"\n🌍 Scraping {country_cfg['country']} ({base_url}) ...")
#         try:
#             res = requests.get(base_url, timeout=30)
#             soup = BeautifulSoup(res.text, "lxml")

#             # Find all links to PDF
#             for link in soup.select("a[href$='.pdf']"):
#                 process_pdf(link, country_cfg, topic="General", page_url=base_url)

#         except Exception as e:
#             print(f"❌ Failed to scrape {country_cfg['country']} -> {e}")
# ================= SCRAPE ALL COUNTRIES =================
def scrape_all_countries():
    """Loop through all countries and process PDFs with effective dates."""
    for country_cfg in COUNTRIES:
        base_url = country_cfg["base_url"]
        print(f"\n🌍 Scraping {country_cfg['country']} ({base_url}) ...")
        try:
            res = requests.get(base_url, timeout=30)
            res.raise_for_status()
            soup = BeautifulSoup(res.text, "lxml")

            # Find all links to PDF or HTML documents
            links = soup.select("a[href]")
            for link in links:
                href = link.get("href")
                if not href:
                    continue

                # Normalize URL
                if href.startswith("/"):
                    href = urljoin(base_url, href)

                # Only HTTP links
                if not href.startswith("http"):
                    continue

                # Extract effective date from text
                text = link.get_text(strip=True) or href
                effective_date = extract_effective_date(text)

                # Process PDF/HTML
                if href.lower().endswith((".pdf", ".html", ".htm")):
                    process_pdf(
                        link,
                        country_cfg,
                        topic="General",
                        page_url=base_url,
                        effective_date=effective_date
                    )

        except Exception as e:
            print(f"❌ Failed to scrape {country_cfg['country']} -> {e}")
