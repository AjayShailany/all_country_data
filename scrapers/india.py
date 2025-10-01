# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from urllib.parse import urljoin
# from hashlib import md5
# from datetime import datetime
# from utils import save_metadata, safe_filename, extract_effective_date
# from config import DOWNLOAD_DIR

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)

# BASE_URL = "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#"

# def extract_file_url(page_url):
#     """Extract actual PDF/DOC URL from .jsp page."""
#     try:
#         res = requests.get(page_url, timeout=10)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "html.parser")
        
#         iframe = soup.select_one("iframe")
#         if iframe and iframe.get("src"):
#             return urljoin(page_url, iframe["src"])
        
#         doc_link = soup.select_one("a[href$='.pdf'], a[href$='.doc'], a[href$='.docx']")
#         if doc_link:
#             return urljoin(page_url, doc_link["href"])
        
#         return None
#     except Exception as e:
#         print(f"❌ Failed to extract file URL from {page_url} -> {e}")
#         return None

# def process_pdf_india(file_url, title):
#     """Download PDF and save metadata."""
#     file_name = safe_filename(title) + os.path.splitext(file_url)[1]
#     local_path = os.path.join(DOWNLOAD_DIR, file_name)

#     # Skip if exists
#     if os.path.exists(local_path):
#         print(f"⏩ Skipped {file_name} (already downloaded)")
#         return
#     from db import run_query
#     existing = run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,))
#     if existing:
#         print(f"⏩ Skipped {file_name} (already in DB)")
#         return

#     try:
#         print(f"⬇️ Downloading -> {file_name}")
#         file_data = requests.get(file_url, timeout=30).content
#         with open(local_path, "wb") as f:
#             f.write(file_data)

#         create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#         modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))
#         effective_date = extract_effective_date(title)

#         metadata = {
#             "country": "India",
#             "docket_id": "CDSCO",
#             "doc_id": file_name,
#             "doc_hash": md5(file_data).hexdigest(),
#             "document_type": "Guideline",
#             "agency_id": "CDSCO",
#             "reference": "Medical Device Diagnostics",
#             "title": title,
#             "url": file_url,
#             "abstract": None,
#             "program_id": None,
#             "publish_date": None,
#             "modifyDate": None,
#             "effective_date": effective_date,
#             "doc_format": os.path.splitext(file_url)[1][1:].upper(),
#             "s3_country_folder": "INDIA",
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

# def scrape_india(country_cfg=None):
#     """Scrape India Medical Device PDFs."""
#     print(f"\n🌍 Scraping India ({BASE_URL}) ...")
#     try:
#         res = requests.get(BASE_URL, timeout=30)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "lxml")

#         table = soup.select_one("#tab3 table")
#         if not table:
#             print("❌ Public Notices table not found!")
#             return

#         for row in table.select("tbody tr"):
#             cols = [td.get_text(strip=True) for td in row.select("td")]
#             if len(cols) < 4:
#                 continue
#             title = cols[1]
#             link_tag = row.select_one("td:nth-child(4) a")
#             if not link_tag or not link_tag.get("href"):
#                 continue

#             file_url = urljoin(BASE_URL, link_tag["href"])
#             if file_url.endswith(".jsp"):
#                 file_url = extract_file_url(file_url)
#                 if not file_url:
#                     continue

#             process_pdf_india(file_url, title)

#     except Exception as e:
#         print(f"❌ Failed to scrape India -> {e}")
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from urllib.parse import urljoin
# from hashlib import md5
# from datetime import datetime
# from utils import save_metadata, safe_filename, extract_effective_date
# from config import DOWNLOAD_DIR
# from concurrent.futures import ThreadPoolExecutor, as_completed

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)
# BASE_URL = "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#"

# def extract_file_url(page_url):
#     """Extract actual PDF/DOC URL from .jsp page with try/except."""
#     try:
#         res = requests.get(page_url, timeout=10)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "html.parser")
        
#         iframe = soup.select_one("iframe")
#         if iframe and iframe.get("src"):
#             return urljoin(page_url, iframe["src"])
        
#         doc_link = soup.select_one("a[href$='.pdf'], a[href$='.doc'], a[href$='.docx']")
#         if doc_link:
#             return urljoin(page_url, doc_link["href"])
        
#         return None
#     except Exception as e:
#         print(f"❌ Failed to extract file URL from {page_url} -> {e}")
#         return None

# def process_pdf_india(file_url, title):
#     """Download PDF and save metadata with try/except and logging."""
#     try:
#         if not file_url:
#             return
#         ext = os.path.splitext(file_url)[1]
#         file_name = safe_filename(title) + ext
#         local_path = os.path.join(DOWNLOAD_DIR, file_name)

#         # Skip if already downloaded or in DB
#         from db import run_query
#         if os.path.exists(local_path):
#             print(f"⏩ Skipped {file_name} (already downloaded)")
#             return
#         if run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,)):
#             print(f"⏩ Skipped {file_name} (already in DB)")
#             return

#         print(f"⬇️ Downloading -> {file_name}")
#         file_data = requests.get(file_url, timeout=30).content
#         with open(local_path, "wb") as f:
#             f.write(file_data)

#         create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#         modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))
#         effective_date = extract_effective_date(title)

#         metadata = {
#             "country": "India",
#             "docket_id": "CDSCO",
#             "doc_id": file_name,
#             "doc_hash": md5(file_data).hexdigest(),
#             "document_type": "Guideline",
#             "agency_id": "CDSCO",
#             "reference": "Medical Device Diagnostics",
#             "title": title,
#             "url": file_url,
#             "abstract": None,
#             "program_id": None,
#             "publish_date": None,
#             "modifyDate": None,
#             "effective_date": effective_date,
#             "doc_format": ext[1:].upper(),
#             "s3_country_folder": "INDIA",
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

# def scrape_india(country_cfg=None, max_workers=5):
#     """Scrape India Medical Device PDFs concurrently."""
#     print(f"\n🌍 Scraping India ({BASE_URL}) ...")
#     try:
#         res = requests.get(BASE_URL, timeout=30)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "lxml")

#         table = soup.select_one("#tab3 table")
#         if not table:
#             print("❌ Public Notices table not found!")
#             return

#         links_to_process = []
#         for row in table.select("tbody tr"):
#             try:
#                 cols = [td.get_text(strip=True) for td in row.select("td")]
#                 if len(cols) < 4:
#                     continue
#                 title = cols[1]
#                 link_tag = row.select_one("td:nth-child(4) a")
#                 if not link_tag or not link_tag.get("href"):
#                     continue
#                 file_url = urljoin(BASE_URL, link_tag["href"])
#                 if file_url.endswith(".jsp"):
#                     file_url = extract_file_url(file_url)
#                     if not file_url:
#                         continue
#                 links_to_process.append((file_url, title))
#             except Exception as e_row:
#                 print(f"❌ Skipping a row due to error -> {e_row}")

#         # Process downloads concurrently
#         with ThreadPoolExecutor(max_workers=max_workers) as executor:
#             futures = [executor.submit(process_pdf_india, url, title) for url, title in links_to_process]
#             for future in as_completed(futures):
#                 future.result()  # catch exceptions

#     except Exception as e:
#         print(f"❌ Failed to scrape India -> {e}")
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from urllib.parse import urljoin, urlparse, unquote
# from hashlib import md5
# from datetime import datetime
# from utils import save_metadata, extract_effective_date
# from config import DOWNLOAD_DIR
# from concurrent.futures import ThreadPoolExecutor, as_completed

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)
# BASE_URL = "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#"

# # --------- SAFE FILENAME FUNCTION ---------
# def safe_filename(title):
#     """Remove invalid Windows characters and limit length."""
#     filename = re.sub(r'[<>:"/\\|?*]', '', title)        # Remove invalid characters
#     filename = re.sub(r'\s+', '_', filename)            # Replace spaces with underscores
#     return filename[:150]                                # Limit length

# # --------- EXTRACT FILE URL ---------
# def extract_file_url(page_url):
#     """Extract actual PDF/DOC URL from .jsp page."""
#     try:
#         res = requests.get(page_url, timeout=10)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "html.parser")
        
#         iframe = soup.select_one("iframe")
#         if iframe and iframe.get("src"):
#             return urljoin(page_url, iframe["src"])
        
#         doc_link = soup.select_one("a[href$='.pdf'], a[href$='.doc'], a[href$='.docx']")
#         if doc_link:
#             return urljoin(page_url, doc_link["href"])
        
#         return None
#     except Exception as e:
#         print(f"❌ Failed to extract file URL from {page_url} -> {e}")
#         return None

# # --------- PROCESS PDF / DOC ---------
# def process_pdf_india(file_url, title):
#     """Download PDF/DOC and save metadata."""
#     try:
#         if not file_url:
#             return

#         # Strip query params from URL for filename
#         parsed = urlparse(file_url)
#         ext = os.path.splitext(parsed.path)[1]
#         file_name = safe_filename(title) + ext
#         local_path = os.path.join(DOWNLOAD_DIR, file_name)

#         # Skip if already downloaded or in DB
#         from db import run_query
#         if os.path.exists(local_path):
#             print(f"⏩ Skipped {file_name} (already downloaded)")
#             return
#         if run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,)):
#             print(f"⏩ Skipped {file_name} (already in DB)")
#             return

#         # Download file
#         print(f"⬇️ Downloading -> {file_name}")
#         file_data = requests.get(file_url, timeout=30).content
#         with open(local_path, "wb") as f:
#             f.write(file_data)

#         # Metadata
#         create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#         modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))
#         effective_date = extract_effective_date(title)

#         metadata = {
#             "country": "India",
#             "docket_id": "CDSCO",
#             "doc_id": file_name,
#             "doc_hash": md5(file_data).hexdigest(),
#             "document_type": "Guideline",
#             "agency_id": "CDSCO",
#             "reference": "Medical Device Diagnostics",
#             "title": title,
#             "url": file_url,
#             "abstract": None,
#             "program_id": None,
#             "publish_date": None,
#             "modifyDate": None,
#             "effective_date": effective_date,
#             "doc_format": ext[1:].upper(),
#             "s3_country_folder": "INDIA",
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

# # --------- SCRAPE INDIA ---------
# def scrape_india(country_cfg=None, max_workers=5):
#     """Scrape India Medical Device PDFs concurrently."""
#     print(f"\n🌍 Scraping India ({BASE_URL}) ...")
#     try:
#         res = requests.get(BASE_URL, timeout=30)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "lxml")

#         table = soup.select_one("#tab3 table")
#         if not table:
#             print("❌ Public Notices table not found!")
#             return

#         links_to_process = []
#         for row in table.select("tbody tr"):
#             try:
#                 cols = [td.get_text(strip=True) for td in row.select("td")]
#                 if len(cols) < 4:
#                     continue
#                 title = cols[1]
#                 link_tag = row.select_one("td:nth-child(4) a")
#                 if not link_tag or not link_tag.get("href"):
#                     continue
#                 file_url = urljoin(BASE_URL, link_tag["href"])
#                 if file_url.endswith(".jsp"):
#                     file_url = extract_file_url(file_url)
#                     if not file_url:
#                         continue
#                 links_to_process.append((file_url, title))
#             except Exception as e_row:
#                 print(f"❌ Skipping a row due to error -> {e_row}")

#         # Concurrent downloads
#         with ThreadPoolExecutor(max_workers=max_workers) as executor:
#             futures = [executor.submit(process_pdf_india, url, title) for url, title in links_to_process]
#             for future in as_completed(futures):
#                 future.result()  # catch exceptions

#     except Exception as e:
#         print(f"❌ Failed to scrape India -> {e}")
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from urllib.parse import urljoin, urlparse, unquote
# from hashlib import md5
# from datetime import datetime
# from utils import save_metadata, extract_effective_date
# from config import DOWNLOAD_DIR
# from concurrent.futures import ThreadPoolExecutor, as_completed

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)
# BASE_URL = "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#"

# # --------- SAFE FILENAME FUNCTION ---------
# def safe_filename(title):
#     """Remove invalid Windows characters and limit length."""
#     filename = re.sub(r'[<>:"/\\|?*]', '', title)        # Remove invalid characters
#     filename = re.sub(r'\s+', '_', filename)            # Replace spaces with underscores
#     return filename[:150]                                # Limit length

# # --------- EXTRACT FILE URL ---------
# def extract_file_url(page_url):
#     """Extract actual PDF/DOC URL from .jsp page."""
#     try:
#         res = requests.get(page_url, timeout=10)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "html.parser")
        
#         # Try iframe first
#         iframe = soup.select_one("iframe")
#         if iframe and iframe.get("src"):
#             return urljoin(page_url, iframe["src"])
        
#         # Then look for direct links
#         doc_link = soup.select_one("a[href$='.pdf'], a[href$='.doc'], a[href$='.docx']")
#         if doc_link:
#             return urljoin(page_url, doc_link["href"])
        
#         return None
#     except Exception as e:
#         print(f"❌ Failed to extract file URL from {page_url} -> {e}")
#         return None

# # --------- PROCESS PDF / DOC ---------
# def process_pdf_india(file_url, title):
#     """Download PDF/DOC and save metadata."""
#     try:
#         if not file_url:
#             return

#         # Strip query params from URL for filename
#         parsed = urlparse(file_url)
#         ext = os.path.splitext(parsed.path)[1]
#         file_name = safe_filename(title) + ext
#         local_path = os.path.join(DOWNLOAD_DIR, file_name)

#         # Skip if already downloaded or already in DB
#         from db import run_query
#         if os.path.exists(local_path):
#             print(f"⏩ Skipped {file_name} (already downloaded)")
#             return
#         if run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,)):
#             print(f"⏩ Skipped {file_name} (already in DB)")
#             return

#         # Download the file
#         print(f"⬇️ Downloading -> {file_name}")
#         file_data = requests.get(file_url, timeout=30).content
#         with open(local_path, "wb") as f:
#             f.write(file_data)

#         # Metadata
#         create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#         modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))
#         effective_date = extract_effective_date(title)

#         metadata = {
#             "country": "India",
#             "docket_id": "CDSCO",
#             "doc_id": file_name,
#             "doc_hash": md5(file_data).hexdigest(),
#             "document_type": "Guideline",
#             "agency_id": "CDSCO",
#             "reference": "Medical Device Diagnostics",
#             "title": title,
#             "url": file_url,
#             "abstract": None,
#             "program_id": None,
#             "publish_date": None,
#             "modifyDate": None,
#             "effective_date": effective_date,
#             "doc_format": ext[1:].upper(),
#             "s3_country_folder": "INDIA",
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

# # --------- SCRAPE INDIA ---------
# def scrape_india(country_cfg=None, max_workers=5):
#     """Scrape India Medical Device PDFs concurrently."""
#     print(f"\n🌍 Scraping India ({BASE_URL}) ...")
#     try:
#         res = requests.get(BASE_URL, timeout=30)
#         res.raise_for_status()
#         soup = BeautifulSoup(res.text, "lxml")

#         table = soup.select_one("#tab3 table")
#         if not table:
#             print("❌ Public Notices table not found!")
#             return

#         links_to_process = []
#         for row in table.select("tbody tr"):
#             try:
#                 cols = [td.get_text(strip=True) for td in row.select("td")]
#                 if len(cols) < 4:
#                     continue
#                 title = cols[1]
#                 link_tag = row.select_one("td:nth-child(4) a")
#                 if not link_tag or not link_tag.get("href"):
#                     continue
#                 file_url = urljoin(BASE_URL, link_tag["href"])

#                 # If it's a .jsp page, extract the real PDF/DOC URL
#                 if file_url.endswith(".jsp"):
#                     extracted_url = extract_file_url(file_url)
#                     if extracted_url:
#                         file_url = extracted_url
#                     else:
#                         print(f"⚠️ No downloadable file found at {file_url}")
#                         continue

#                 # Append all PDFs/DOCs to process
#                 links_to_process.append((file_url, title))
#             except Exception as e_row:
#                 print(f"❌ Skipping a row due to error -> {e_row}")

#         # Concurrent downloads
#         with ThreadPoolExecutor(max_workers=max_workers) as executor:
#             futures = [executor.submit(process_pdf_india, url, title) for url, title in links_to_process]
#             for future in as_completed(futures):
#                 future.result()  # catch exceptions

#     except Exception as e:
#         print(f" Failed to scrape India -> {e}")
import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from hashlib import md5
from datetime import datetime
from utils import save_metadata, extract_effective_date
from config import DOWNLOAD_DIR
from concurrent.futures import ThreadPoolExecutor, as_completed

os.makedirs(DOWNLOAD_DIR, exist_ok=True)
BASE_URL = "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#"

# --------- SAFE FILENAME FUNCTION ---------
def safe_filename(title):
    filename = re.sub(r'[<>:"/\\|?*]', '', title)
    filename = re.sub(r'\s+', '_', filename)
    return filename[:150]

# --------- EXTRACT FILE URL ---------
def extract_file_urls(page_url):
    """
    Extract all PDF/DOC/DOCX URLs from a page.
    Returns a list of full URLs.
    """
    urls = []
    try:
        res = requests.get(page_url, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        # Iframe src
        iframe = soup.select_one("iframe")
        if iframe and iframe.get("src"):
            urls.append(urljoin(page_url, iframe["src"]))

        # All document links
        doc_links = soup.select("a[href$='.pdf'], a[href$='.doc'], a[href$='.docx']")
        for link in doc_links:
            urls.append(urljoin(page_url, link["href"]))

    except Exception as e:
        print(f" Failed to extract file URLs from {page_url} -> {e}")
    return urls

# --------- PROCESS PDF / DOC ---------
def process_file_india(file_url, title):
    """Download file and save metadata."""
    try:
        if not file_url:
            return

        parsed = urlparse(file_url)
        ext = os.path.splitext(parsed.path)[1]
        file_name = safe_filename(title) + ext
        local_path = os.path.join(DOWNLOAD_DIR, file_name)

        from db import run_query
        if os.path.exists(local_path):
            print(f" Skipped {file_name} (already downloaded)")
            return
        if run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,)):
            print(f" Skipped {file_name} (already in DB)")
            return

        print(f"⬇ Downloading -> {file_name}")
        file_data = requests.get(file_url, timeout=30).content
        with open(local_path, "wb") as f:
            f.write(file_data)

        create_date = datetime.fromtimestamp(os.path.getctime(local_path))
        modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))
        effective_date = extract_effective_date(title)

        metadata = {
            "country": "India",
            "docket_id": "CDSCO",
            "doc_id": file_name,
            "doc_hash": md5(file_data).hexdigest(),
            "document_type": "Guideline",
            "agency_id": "CDSCO",
            "reference": "Medical Device Diagnostics",
            "title": title,
            "url": file_url,
            "abstract": None,
            "program_id": None,
            "publish_date": None,
            "modifyDate": None,
            "effective_date": effective_date,
            "doc_format": ext[1:].upper(),
            "s3_country_folder": "INDIA",
            "aws_bucket": None,
            "aws_key": None,
            "s3_link_url": None,
            "in_elastic": False,
            "create_date": create_date,
            "modified_date": modified_date
        }

        save_metadata(metadata)
        print(f" Processed {file_name} | Effective Date: {effective_date}")

    except Exception as e:
        print(f"Failed {file_url} -> {e}")

# --------- SCRAPE INDIA ---------
def scrape_india(country_cfg=None, max_workers=5):
    """Scrape all India Medical Device PDFs/DOCs concurrently."""
    print(f"\n Scraping India ({BASE_URL}) ...")
    try:
        res = requests.get(BASE_URL, timeout=30)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "lxml")

        table = soup.select_one("#tab3 table")
        if not table:
            print(" Public Notices table not found!")
            return

        links_to_process = []

        for row in table.select("tbody tr"):
            try:
                cols = [td.get_text(strip=True) for td in row.select("td")]
                if len(cols) < 4:
                    continue
                title = cols[1]
                link_tag = row.select_one("td:nth-child(4) a")
                if not link_tag or not link_tag.get("href"):
                    continue
                url = urljoin(BASE_URL, link_tag["href"])

                # If it's a .jsp page, extract all PDFs/DOCs
                if url.endswith(".jsp"):
                    extracted_urls = extract_file_urls(url)
                    if not extracted_urls:
                        print(f" No downloadable file found at {url}")
                        continue
                    for file_url in extracted_urls:
                        links_to_process.append((file_url, title))
                else:
                    # Direct PDF/DOC link
                    links_to_process.append((url, title))

            except Exception as e_row:
                print(f" Skipping a row due to error -> {e_row}")

        # Concurrent downloads
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(process_file_india, url, title) for url, title in links_to_process]
            for future in as_completed(futures):
                future.result()  # catch exceptions

    except Exception as e:
        print(f" Failed to scrape India -> {e}")
