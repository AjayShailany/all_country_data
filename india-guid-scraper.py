import requests
from bs4 import BeautifulSoup
import csv
import os
import re
from urllib.parse import urljoin, urlparse

# URL of the page to scrape
url = "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#"

# Folder to save downloaded files
download_folder = "cdsco_files"
os.makedirs(download_folder, exist_ok=True)

# Helper function to sanitize filenames for Windows
def sanitize_filename(url_or_title):
    """
    Convert URL or title to a safe filename for Windows.
    """
    if url_or_title.startswith('http'):
        path = urlparse(url_or_title).path
        filename = os.path.basename(path)
    else:
        filename = url_or_title
    if not filename:
        filename = "file"  # Fallback
    # Replace unsafe characters
    filename = re.sub(r'[<>:"/\\|?*]', "_", filename)
    # Truncate long filenames
    filename = filename[:200]
    return filename

# Helper function to extract file URL from a .jsp page
def extract_file_url(page_url):
    """
    Extract the actual file URL (e.g., PDF) from a .jsp page.
    """
    try:
        res = requests.get(page_url, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        
        # Check for iframe src
        iframe = soup.select_one("iframe")
        if iframe and iframe.get("src"):
            file_url = urljoin(page_url, iframe["src"])
            print(f"Extracted file URL from iframe: {file_url}")
            return file_url
        
        # Check for file URL in HTML comments
        comments = soup.find_all(string=lambda text: isinstance(text, str) and (".pdf" in text.lower() or ".doc" in text.lower()))
        for comment in comments:
            match = re.search(r'(/opencms/resources/.*?[.](pdf|doc|docx))', comment, re.IGNORECASE)
            if match:
                file_url = urljoin(page_url, match.group(1))
                print(f"Extracted file URL from comment: {file_url}")
                return file_url
        
        # Look for any PDF/DOC link in the page
        doc_link = soup.select_one("a[href$='.pdf'], a[href$='.doc'], a[href$='.docx']")
        if doc_link:
            file_url = urljoin(page_url, doc_link["href"])
            print(f"Extracted file URL from link: {file_url}")
            return file_url
        
        print(f"No file URL found in {page_url}")
        return None
    except Exception as e:
        print(f"Failed to extract file URL from {page_url}: {e}")
        return None

# Get page content
try:
    res = requests.get(url, timeout=10)
    res.raise_for_status()
    print("Main page loaded successfully.")
except Exception as e:
    print(f"Failed to load main page {url}: {e}")
    exit(1)

# Parse page with BeautifulSoup
soup = BeautifulSoup(res.text, "html.parser")

# Select the Public Notices table
table = soup.select_one("#tab3 table")
if not table:
    print("Public Notices table not found on the page.")
    exit(1)

# Extract table headers
headers = ["S.no", "Title", "Release Date", "Link", "Pdf Size", "Doc Format"]

data = []

# Loop through table rows
for row in table.select("tbody tr"):
    cols = [td.get_text(strip=True) for td in row.select("td")]
    if len(cols) < 5:
        print(f"Skipping row with insufficient columns: {cols}")
        continue
    
    s_no = cols[0]
    title = cols[1]
    release_date = cols[2]
    pdf_size = cols[4]
    doc_format = "PDF"  # Default, will update if different
    link_tag = row.select_one("td:nth-child(4) a")
    href = link_tag["href"] if link_tag else None
    final_url = None

    if href:
        full_url = urljoin(url, href)
        print(f"Processing link: {full_url}")

        # Since it's a .jsp link, extract the actual file URL
        file_url = extract_file_url(full_url)
        if file_url:
            final_url = file_url
            ext = os.path.splitext(file_url)[1][1:].upper()  # Get extension in upper case
            doc_format = ext if ext else "PDF"
        else:
            final_url = full_url
            doc_format = "UNKNOWN"

        # Download the file
        file_name = sanitize_filename(title) + f".{doc_format.lower()}"
        file_path = os.path.join(download_folder, file_name)
        try:
            r = requests.get(final_url, timeout=10)
            r.raise_for_status()
            with open(file_path, "wb") as f:
                f.write(r.content)
            print(f"Downloaded: {file_path}")
        except Exception as e:
            print(f"Failed to download {final_url}: {e}")
    else:
        print(f"No link found for row with title: {title}")

    data.append([s_no, title, release_date, final_url, pdf_size, doc_format])

# Save table data to CSV
csv_file = "cdsco_public_notices.csv"
try:
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data)
    print(f"Table data saved to {csv_file}")
except Exception as e:
    print(f"Failed to save CSV file {csv_file}: {e}")
    
# import requests
# from bs4 import BeautifulSoup
# import csv

# url = "https://cdsco.gov.in/opencms/opencms/en/Medical-Device-Diagnostics/Medical-Device-Diagnostics/#"
# res = requests.get(url)
# soup = BeautifulSoup(res.text, "html.parser")

# # Select the Public Notices table
# table = soup.select_one("#tab3 table")

# data = []
# # Optional: get table headers
# headers = [th.get_text(strip=True) for th in table.select("thead th")]
# headers.append("Link")  # Add a column for links

# for row in table.select("tbody tr"):
#     cols = [td.get_text(strip=True) for td in row.select("td")]
#     link = row.select_one("td a")["href"] if row.select_one("td a") else None
#     cols.append(link)
#     data.append(cols)

# # Write to CSV
# with open("cdsco_public_notices.csv", "w", newline="", encoding="utf-8") as f:
#     writer = csv.writer(f)
#     writer.writerow(headers)  # Write headers
#     writer.writerows(data)    # Write data

# print("Data saved to cdsco_public_notices.csv")
