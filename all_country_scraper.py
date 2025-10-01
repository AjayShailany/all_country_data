
# import os
# import requests
# from bs4 import BeautifulSoup
# from hashlib import md5
# from datetime import datetime
# import mysql.connector
# import re
# from urllib.parse import unquote, urljoin
# from config import db_config, DOWNLOAD_DIR, COUNTRIES  

# # ========= DB FUNCTIONS =========
# def run_query(query, values=None):
#     try:
#         conn = mysql.connector.connect(**db_config)
#         with conn:
#             with conn.cursor(dictionary=True) as cursor:
#                 if values:
#                     cursor.execute(query, values)
#                 else:
#                     cursor.execute(query)
#                 query_type = query.strip().split()[0].upper()
#                 if query_type == "INSERT":
#                     conn.commit()
#                     return cursor.lastrowid
#                 elif query_type == "SELECT":
#                     return cursor.fetchall()
#                 else:
#                     conn.commit()
#                     return True
#     except Exception as e:
#         print("MySQL Error:", e)
#         return None

# # ========= SAFE FILENAME =========
# def safe_filename(url):
#     name = unquote(url.split("/")[-1])
#     return re.sub(r'[\\/:"*?<>|]+', "_", name)

# # ========= TABLE CREATION =========
# def create_table():
#     query = """
#     CREATE TABLE IF NOT EXISTS guidelines_all (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         country VARCHAR(100),
#         docket_id VARCHAR(255),
#         doc_id VARCHAR(255),
#         doc_hash VARCHAR(255),
#         document_type VARCHAR(100),
#         agency_id VARCHAR(100),
#         reference TEXT,
#         title TEXT,
#         url TEXT,
#         abstract TEXT,
#         program_id VARCHAR(100),
#         publish_date VARCHAR(100),
#         modifyDate VARCHAR(100),
#         effective_date VARCHAR(100),
#         doc_format VARCHAR(50),
#         s3_country_folder VARCHAR(100),
#         aws_bucket VARCHAR(255),
#         aws_key TEXT,
#         s3_link_url TEXT,
#         in_elastic BOOLEAN,
#         create_date DATETIME,
#         modified_date DATETIME
#     )
#     """
#     run_query(query)

# # ========= SAVE METADATA =========
# def save_metadata(metadata):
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
#         print(f"Metadata saved! Insert ID: {row_id}")
#     else:
#         print(" Failed to save metadata.")

# # ========= PDF PROCESSING =========
# def process_pdf(link, country_cfg, topic, page_url):
#     file_url = urljoin(page_url, link["href"])
#     file_name = safe_filename(file_url)
#     local_path = os.path.join(DOWNLOAD_DIR, file_name)
#     title = link.get_text(strip=True) or file_name

#     if os.path.exists(local_path):
#         print(f"Skipped {file_name} (already downloaded)")
#         return

#     check_query = "SELECT id FROM guidelines_all WHERE doc_id=%s"
#     existing = run_query(check_query, (file_name,))
#     if existing:
#         print(f" Skipped {file_name} (already in DB)")
#         return

#     try:
#         file_data = requests.get(file_url, timeout=30).content
#         with open(local_path, "wb") as f:
#             f.write(file_data)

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
#             "doc_format": file_name.split(".")[-1].upper(),
#             "s3_country_folder": country_cfg["country"].upper(),
#             "aws_bucket": None,
#             "aws_key": None,
#             "s3_link_url": None,
#             "in_elastic": False,
#             "create_date": create_date,
#             "modified_date": modified_date
#         }

#         save_metadata(metadata)
#         print(f"Downloaded & processed {file_name}")

#     except Exception as e:
#         print(f" Failed {file_url} -> {e}")

# # ========= SCRAPER =========
# def scrape_country(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\nScraping {country_cfg['country']} ...")

#     try:
#         response = requests.get(base_url, timeout=30)
#         response.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch page {base_url} -> {e}")
#         return

#     soup = BeautifulSoup(response.text, "lxml")
   

#     # ===== Singapore HSA special logic =====
#     # if country_cfg["country"].lower() == "singapore":
#     #     sections = soup.select("div.field-items div.field-item")
#     #     if not sections:
#     #         print("⚠️ No sections found for HSA Singapore!")
#     #     else:
#     #         for sec in sections:
#     #             heading_tag = sec.find(["h2", "h3", "h4"])
#     #             topic = heading_tag.get_text(strip=True) if heading_tag else "General"
#     #             pdf_links = sec.select("a[href$='.pdf']")
#     #             if not pdf_links:
#     #                 continue
#     #             for link in pdf_links:
#     #                 process_pdf(link, country_cfg, topic, base_url)
#     #     return  # Singapore done

#     # ===== Other countries =====
#     pages = country_cfg.get("pages", 1)
#     page_range = range(pages) if pages > 1 else [None]

#     for page_num in page_range:
#         url = f"{base_url}&page={page_num}" if page_num is not None else base_url
#         print(f"\nScraping page {page_num + 1 if page_num is not None else 1} ({url}) ...")

#         try:
#             response = requests.get(url, timeout=30)
#             response.raise_for_status()
#         except Exception as e:
#             print(f"❌ Failed to fetch page {url} -> {e}")
#             continue

#         soup = BeautifulSoup(response.text, "lxml")
#         pdf_links = soup.select("a[href$='.pdf']")
#         if not pdf_links:
#             print("⚠️ No PDF links found on this page!")
#             continue
#         for link in pdf_links:
#             process_pdf(link, country_cfg, topic=None, page_url=url)


# # ========= MAIN =========
# if __name__ == "__main__":
#     os.makedirs(DOWNLOAD_DIR, exist_ok=True)
#     create_table()

#     for country_cfg in COUNTRIES:
#         scrape_country(country_cfg)
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from hashlib import md5
# from datetime import datetime
# from urllib.parse import unquote, urljoin
# import mysql.connector
# from config import db_config, DOWNLOAD_DIR, COUNTRIES  

# # ========= DB FUNCTIONS =========
# def run_query(query, values=None):
#     try:
#         conn = mysql.connector.connect(**db_config)
#         with conn:
#             with conn.cursor(dictionary=True) as cursor:
#                 if values:
#                     cursor.execute(query, values)
#                 else:
#                     cursor.execute(query)
#                 query_type = query.strip().split()[0].upper()
#                 if query_type == "INSERT":
#                     conn.commit()
#                     return cursor.lastrowid
#                 elif query_type == "SELECT":
#                     return cursor.fetchall()
#                 else:
#                     conn.commit()
#                     return True
#     except Exception as e:
#         print("MySQL Error:", e)
#         return None

# # ========= SAFE FILENAME =========
# def safe_filename(url):
#     name = unquote(url.split("/")[-1])
#     return re.sub(r'[\\/:"*?<>|]+', "_", name)

# # ========= TABLE CREATION =========
# def create_table():
#     query = """
#     CREATE TABLE IF NOT EXISTS guidelines_all (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         country VARCHAR(100),
#         docket_id VARCHAR(255),
#         doc_id VARCHAR(255),
#         doc_hash VARCHAR(255),
#         document_type VARCHAR(100),
#         agency_id VARCHAR(100),
#         reference TEXT,
#         title TEXT,
#         url TEXT,
#         abstract TEXT,
#         program_id VARCHAR(100),
#         publish_date VARCHAR(100),
#         modifyDate VARCHAR(100),
#         effective_date VARCHAR(100),
#         doc_format VARCHAR(50),
#         s3_country_folder VARCHAR(100),
#         aws_bucket VARCHAR(255),
#         aws_key TEXT,
#         s3_link_url TEXT,
#         in_elastic BOOLEAN,
#         create_date DATETIME,
#         modified_date DATETIME
#     )
#     """
#     run_query(query)

# # ========= SAVE METADATA =========
# def save_metadata(metadata):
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
#         print(f"✅ Metadata saved! Insert ID: {row_id}")
#     else:
#         print("❌ Failed to save metadata.")

# # ========= PDF PROCESSING =========
# def process_pdf(link, country_cfg, topic, page_url):
#     file_url = urljoin(page_url, link["href"])
#     file_name = safe_filename(file_url)
#     local_path = os.path.join(DOWNLOAD_DIR, file_name)
#     title = link.get_text(strip=True) or file_name

#     # check local file
#     if os.path.exists(local_path):
#         print(f"⏩ Skipped {file_name} (already downloaded)")
#         return

#     # check in DB
#     check_query = "SELECT id FROM guidelines_all WHERE doc_id=%s"
#     existing = run_query(check_query, (file_name,))
#     if existing:
#         print(f"⏩ Skipped {file_name} (already in DB)")
#         return

#     try:
#         file_data = requests.get(file_url, timeout=30).content
#         with open(local_path, "wb") as f:
#             f.write(file_data)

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
#             "doc_format": file_name.split(".")[-1].upper(),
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


# def scrape_singapore(country_cfg, soup, base_url):
#     sections = soup.select("h2") or []

#     for sec in sections:
#         outer_topic = sec.get_text(strip=True)
#         print(f"\n📂 MAIN TOPIC: {outer_topic}")

#         next_block = sec.find_next_sibling()
#         while next_block and next_block.name not in ["h2", "h1"]:
#             sub_head = next_block.select_one("h3, strong")
#             sub_topic = sub_head.get_text(strip=True) if sub_head else outer_topic
#             if sub_head:
#                 print(f"   📝 SUB TOPIC: {sub_topic}")

#             links = next_block.select("a")
#             for link in links:
#                 title = link.get_text(strip=True) or "Untitled"
#                 href = link.get("href") or link.get("data-file") or link.get("data-href")
#                 if not href:
#                     print(f"      ⚠️ Skipped empty link: {title}")
#                     continue

#                 topic_full = f"{outer_topic} - {sub_topic}" if sub_topic else outer_topic
#                 process_pdf(link, country_cfg, topic_full, base_url)  # अब सभी links process होंगे

#             next_block = next_block.find_next_sibling()

# # ========= SCRAPER =========
# def scrape_country(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n🌍 Scraping {country_cfg['country']} ({base_url}) ...")

#     try:
#         response = requests.get(base_url, timeout=30)
#         response.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch page {base_url} -> {e}")
#         return

#     soup = BeautifulSoup(response.text, "lxml")

#     # Singapore ke liye special logic
#     if country_cfg["country"].lower() == "singapore":
#         scrape_singapore(country_cfg, soup, base_url)
#         return

#     # Normal countries
#     pages = country_cfg.get("pages", 1)
#     page_range = range(pages) if pages > 1 else [None]

#     for page_num in page_range:
#         url = f"{base_url}&page={page_num}" if page_num is not None else base_url
#         print(f"\n➡️ Scraping page {page_num + 1 if page_num is not None else 1} ({url}) ...")

#         try:
#             response = requests.get(url, timeout=30)
#             response.raise_for_status()
#         except Exception as e:
#             print(f"❌ Failed to fetch page {url} -> {e}")
#             continue

#         soup = BeautifulSoup(response.text, "lxml")
#         pdf_links = soup.select("a[href$='.pdf']")
#         if not pdf_links:
#             print("⚠️ No PDF links found on this page!")
#             continue
#         for link in pdf_links:
#             process_pdf(link, country_cfg, topic="General", page_url=url)

# # ========= MAIN =========
# if __name__ == "__main__":
#     os.makedirs(DOWNLOAD_DIR, exist_ok=True)
#     create_table()

#     for country_cfg in COUNTRIES:
#         scrape_country(country_cfg)
# import os
# import re
# import requests
# from bs4 import BeautifulSoup
# from hashlib import md5
# from datetime import datetime
# import pdfkit
# from urllib.parse import unquote, urljoin
# import mysql.connector
# from config import db_config, DOWNLOAD_DIR, COUNTRIES  

# # ========= DB FUNCTIONS =========
# def run_query(query, values=None):
#     try:
#         conn = mysql.connector.connect(**db_config)
#         with conn:
#             with conn.cursor(dictionary=True) as cursor:
#                 if values:
#                     cursor.execute(query, values)
#                 else:
#                     cursor.execute(query)
#                 query_type = query.strip().split()[0].upper()
#                 if query_type == "INSERT":
#                     conn.commit()
#                     return cursor.lastrowid
#                 elif query_type == "SELECT":
#                     return cursor.fetchall()
#                 else:
#                     conn.commit()
#                     return True
#     except Exception as e:
#         print("MySQL Error:", e)
#         return None

# # ========= SAFE FILENAME =========
# def safe_filename(url):
#     name = unquote(url.split("/")[-1])
#     return re.sub(r'[\\/:"*?<>|]+', "_", name)

# # ========= TABLE CREATION =========
# def create_table():
#     query = """
#     CREATE TABLE IF NOT EXISTS guidelines_all (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         country VARCHAR(100),
#         docket_id VARCHAR(255),
#         doc_id VARCHAR(255),
#         doc_hash VARCHAR(255),
#         document_type VARCHAR(100),
#         agency_id VARCHAR(100),
#         reference TEXT,
#         title TEXT,
#         url TEXT,
#         abstract TEXT,
#         program_id VARCHAR(100),
#         publish_date VARCHAR(100),
#         modifyDate VARCHAR(100),
#         effective_date VARCHAR(100),
#         doc_format VARCHAR(50),
#         s3_country_folder VARCHAR(100),
#         aws_bucket VARCHAR(255),
#         aws_key TEXT,
#         s3_link_url TEXT,
#         in_elastic BOOLEAN,
#         create_date DATETIME,
#         modified_date DATETIME
#     )
#     """
#     run_query(query)

# # ========= SAVE METADATA =========
# def save_metadata(metadata):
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
#         print(f"✅ Metadata saved! Insert ID: {row_id}")
#     else:
#         print("❌ Failed to save metadata.")

# # ========= PDF PROCESSING =========
# def process_pdf(link, country_cfg, topic, page_url):
#     file_url = urljoin(page_url, link["href"])
#     file_name = safe_filename(file_url)
#     local_path = os.path.join(DOWNLOAD_DIR, file_name)
#     title = link.get_text(strip=True) or file_name

#     # check local file
#     if os.path.exists(local_path):
#         print(f"⏩ Skipped {file_name} (already downloaded)")
#         return

#     # check in DB
#     check_query = "SELECT id FROM guidelines_all WHERE doc_id=%s"
#     existing = run_query(check_query, (file_name,))
#     if existing:
#         print(f"⏩ Skipped {file_name} (already in DB)")
#         return

#     try:
#         file_data = requests.get(file_url, timeout=30).content
#         with open(local_path, "wb") as f:
#             f.write(file_data)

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
#             "doc_format": file_name.split(".")[-1].upper(),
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

# # ========= SINGAPORE SCRAPER =========
# def scrape_singapore(country_cfg, soup, base_url):
#     sections = soup.select("h2") or []
#     for sec in sections:
#         outer_topic = sec.get_text(strip=True)
#         print(f"\n📂 MAIN TOPIC: {outer_topic}")

#         next_block = sec.find_next_sibling()
#         while next_block and next_block.name not in ["h2", "h1"]:
#             sub_head = next_block.select_one("h3, strong")
#             sub_topic = sub_head.get_text(strip=True) if sub_head else outer_topic
#             if sub_head:
#                 print(f"   📝 SUB TOPIC: {sub_topic}")

#             links = next_block.select("a")
#             for link in links:
#                 title = link.get_text(strip=True) or "Untitled"
#                 href = link.get("href") or link.get("data-file") or link.get("data-href")
#                 if not href:
#                     print(f"      ⚠️ Skipped empty link: {title}")
#                     continue

#                 topic_full = f"{outer_topic} - {sub_topic}" if sub_topic else outer_topic
#                 process_pdf(link, country_cfg, topic_full, base_url)

#             next_block = next_block.find_next_sibling()

# # ========= KOREA (MFDS) SCRAPER =========

# def scrape_korea(country_cfg, base_url, pages=1):
#     for page_num in range(1, pages + 1):
#         url = f"{base_url}&page={page_num}"
#         print(f"\n➡️ Scraping Korea page {page_num} ({url}) ...")

#         try:
#             res = requests.get(url, timeout=30)
#             res.raise_for_status()
#         except Exception as e:
#             print(f"❌ Failed to fetch page {url} -> {e}")
#             continue

#         soup = BeautifulSoup(res.text, "lxml")
#         rows = soup.select("div.bbs_list01 li")
#         if not rows:
#             print("⚠️ No rows found in MFDS list.")
#             continue

#         for row in rows:
#             # Link for the document view page (ignored)
#             view_link = row.select_one("div.center_column a[href]")
#             if not view_link:
#                 continue

#             # Link for actual download
#             download_link = row.select_one("div.center_column a[href*='down.do']")
#             if not download_link:
#                 continue

#             # Use actual BeautifulSoup element instead of fake dict
#             file_url = urljoin(base_url, download_link["href"])
#             title = download_link.get_text(strip=True) or "Untitled"

#             print(f"🔗 {title} | {file_url}")

#             # Create a new <a> tag dynamically so process_pdf works as before
#             from bs4 import Tag
#             fake_a = Tag(name="a", attrs={"href": file_url})
#             fake_a.string = title

#             process_pdf(fake_a, country_cfg, topic=title, page_url=base_url)


# # ========= CANADA SCRAPER =========
# def scrape_canada(country_cfg, base_url):
#     # ✅ Ensure the correct URL
#     base_url = "https://www.canada.ca/en/health-canada/services/drugs-health-products/medical-devices/application-information/guidance-documents.html"
#     print(f"\n🌍 Scraping Canada ({base_url}) ...")

#     try:
#         res = requests.get(base_url, timeout=30)
#         res.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch Canada page -> {e}")
#         return

#     soup = BeautifulSoup(res.text, "lxml")

#     # Updated selector: PDFs inside content area
#     guidance_links = soup.select("div[class*='content'] a[href]")

#     if not guidance_links:
#         print("⚠️ No guidance links found!")
#         return

#     for link in guidance_links:
#         title = link.get_text(strip=True)
#         if not title:
#             continue

#         href = link.get("href")
#         if not href:
#             continue

#         guidance_url = urljoin(base_url, href)
#         file_name = safe_filename(title) + ".pdf"
#         local_path = os.path.join(DOWNLOAD_DIR, file_name)

#         # Check DB duplication
#         existing = run_query("SELECT id FROM guidelines_all WHERE doc_id=%s", (file_name,))
#         if existing:
#             print(f"⏩ Skipped {file_name} (already in DB)")
#             continue

#         try:
#             # STEP 1: If link is a PDF, download directly
#             if href.lower().endswith(".pdf"):
#                 file_data = requests.get(guidance_url, timeout=30).content
#                 with open(local_path, "wb") as f:
#                     f.write(file_data)
#                 print(f"⬇️ Saved PDF: {file_name}")

#             else:
#                 # STEP 2: Otherwise, convert HTML page → PDF
#                 pdfkit.from_url(guidance_url, local_path, configuration=PDFKIT_CONFIG)
#                 with open(local_path, "rb") as f:
#                     file_data = f.read()
#                 print(f"📄 Converted HTML to PDF: {file_name}")

#             # File timestamps
#             create_date = datetime.fromtimestamp(os.path.getctime(local_path))
#             modified_date = datetime.fromtimestamp(os.path.getmtime(local_path))

#             # Metadata
#             metadata = {
#                 "country": country_cfg["country"],
#                 "docket_id": country_cfg.get("docket_id", ""),
#                 "doc_id": file_name,
#                 "doc_hash": md5(file_data).hexdigest(),
#                 "document_type": country_cfg.get("document_type", ""),
#                 "agency_id": country_cfg.get("agency_id", ""),
#                 "reference": "Medical Devices Guidance Documents",
#                 "title": title,
#                 "url": guidance_url,
#                 "abstract": None,
#                 "program_id": None,
#                 "publish_date": None,
#                 "modifyDate": None,
#                 "effective_date": None,
#                 "doc_format": "PDF",
#                 "s3_country_folder": country_cfg["country"].upper(),
#                 "aws_bucket": None,
#                 "aws_key": None,
#                 "s3_link_url": None,
#                 "in_elastic": False,
#                 "create_date": create_date,
#                 "modified_date": modified_date
#             }

#             save_metadata(metadata)

#         except Exception as e:
#             print(f"❌ Failed {guidance_url} -> {e}")

# # ========= SCRAPER =========
# def scrape_country(country_cfg):
#     base_url = country_cfg["url"]
#     print(f"\n🌍 Scraping {country_cfg['country']} ({base_url}) ...")

#     try:
#         response = requests.get(base_url, timeout=30)
#         response.raise_for_status()
#     except Exception as e:
#         print(f"❌ Failed to fetch page {base_url} -> {e}")
#         return

#     soup = BeautifulSoup(response.text, "lxml")

#     # Singapore special logic
#     if country_cfg["country"].lower() == "singapore":
#         scrape_singapore(country_cfg, soup, base_url)
#         return

#     # Korea (MFDS) special logic
#     if country_cfg["country"].lower() == "korea":
#         pages = country_cfg.get("pages", 1)
#         scrape_korea(country_cfg, base_url, pages)
#         return

#     # Normal countries
#     pages = country_cfg.get("pages", 1)
#     page_range = range(pages) if pages > 1 else [None]

#     for page_num in page_range:
#         url = f"{base_url}&page={page_num}" if page_num is not None else base_url
#         print(f"\n➡️ Scraping page {page_num + 1 if page_num is not None else 1} ({url}) ...")

#         try:
#             response = requests.get(url, timeout=30)
#             response.raise_for_status()
#         except Exception as e:
#             print(f"❌ Failed to fetch page {url} -> {e}")
#             continue

#         soup = BeautifulSoup(response.text, "lxml")
#         pdf_links = soup.select("a[href$='.pdf']")
#         if not pdf_links:
#             print("⚠️ No PDF links found on this page!")
#             continue
#         for link in pdf_links:
#             process_pdf(link, country_cfg, topic="General", page_url=url)

# # ========= MAIN =========
# if __name__ == "__main__":
#     os.makedirs(DOWNLOAD_DIR, exist_ok=True)
#     create_table()

#     for country_cfg in COUNTRIES:
#         scrape_country(country_cfg)
# import os
# from config import COUNTRIES, DOWNLOAD_DIR
# from db import run_query as run_query, create_table


# from scrapers.canada import scrape_canada
# from scrapers.singapore import scrape_singapore
# from scrapers.india import scrape_india
# from scrapers.south_africa import scrape_south_africa
# from scrapers.nigeria import scrape_nigeria
# from scrapers.saudi import scrape_saudi
# from bs4 import BeautifulSoup
# import requests

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)
# create_table()

# for country_cfg in COUNTRIES:
#     country = country_cfg["country"].lower()
    
    

#     if country == "canada":
#         scrape_canada(country_cfg)
#     elif country == "singapore":
#         try:
#             res = requests.get(country_cfg["url"], timeout=30)
#             res.raise_for_status()
#             soup = BeautifulSoup(res.text, "lxml")
#             scrape_singapore(country_cfg, soup)
#         except Exception as e:
#             print(f" Failed Singapore page -> {e}")
#     elif country == "south africa":
#         scrape_south_africa(country_cfg)
#     elif country == "nigeria":
#         scrape_nigeria(country_cfg)
#     elif country == "saudi":
#         scrape_saudi(country_cfg)
#     else:
#         print(f" Country {country_cfg['country']} not handled yet.")
# import os
# from config import COUNTRIES, DOWNLOAD_DIR
# from db import run_query, create_table

# from scrapers.canada import scrape_canada
# from scrapers.singapore import scrape_singapore
# from scrapers.india import scrape_india
# from scrapers.south_africa import scrape_south_africa
# from scrapers.nigeria import scrape_nigeria
# from scrapers.saudi import scrape_saudi
# from bs4 import BeautifulSoup
# import requests

# os.makedirs(DOWNLOAD_DIR, exist_ok=True)
# create_table()

# for country_cfg in COUNTRIES:
#     country = country_cfg["country"].lower()
    
#     if country == "india":
#         scrape_india(country_cfg)
#     elif country == "canada":
#         scrape_canada(country_cfg)
#     elif country == "singapore":
#         try:
#             res = requests.get(country_cfg["url"], timeout=30)
#             res.raise_for_status()
#             soup = BeautifulSoup(res.text, "lxml")
#             scrape_singapore(country_cfg, soup)
#         except Exception as e:
#             print(f"❌ Failed Singapore page -> {e}")
#     elif country == "south africa":
#         scrape_south_africa(country_cfg)
#     elif country == "nigeria":
#         scrape_nigeria(country_cfg)
#     elif country == "saudi":
#         scrape_saudi(country_cfg)
#     else:
#         print(f"⚠️ Country {country_cfg['country']} not handled yet.")
import os
from config import COUNTRIES, DOWNLOAD_DIR
from db import run_query, create_table

from scrapers.canada import scrape_canada
from scrapers.singapore import scrape_singapore
from scrapers.india import scrape_india
from scrapers.south_africa import scrape_south_africa
from scrapers.nigeria import scrape_nigeria
from scrapers.saudi import scrape_saudi
from scrapers.ireland import scrape_ireland   #  Ireland scraper import
from scrapers.belgium import scrape_belgium

from bs4 import BeautifulSoup
import requests

os.makedirs(DOWNLOAD_DIR, exist_ok=True)
create_table()

for country_cfg in COUNTRIES:
    country = country_cfg["country"].lower()
    
    if country == "india":
        scrape_india(country_cfg)
    elif country == "canada":
        scrape_canada(country_cfg)
    elif country == "singapore":
        try:
            res = requests.get(country_cfg["url"], timeout=30)
            res.raise_for_status()
            soup = BeautifulSoup(res.text, "lxml")
            scrape_singapore(country_cfg, soup)
        except Exception as e:
            print(f" Failed Singapore page -> {e}")
    elif country == "south africa":
        scrape_south_africa(country_cfg)
    elif country == "nigeria":
        scrape_nigeria(country_cfg)
    elif country == "saudi":
        scrape_saudi(country_cfg)
    elif country == "ireland":   #  Ireland handler
        scrape_ireland(country_cfg)
    elif country == "belgium":
      scrape_belgium(country_cfg)
   
    else:
        print(f" Country {country_cfg['country']} not handled yet.")
