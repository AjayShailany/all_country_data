from bs4 import BeautifulSoup
from utils import process_pdf

def scrape_singapore(country_cfg, soup):
    sections = soup.select("h2") or []
    for sec in sections:
        outer_topic = sec.get_text(strip=True)
        print(f"\n MAIN TOPIC: {outer_topic}")

        next_block = sec.find_next_sibling()
        while next_block and next_block.name not in ["h2", "h1"]:
            sub_head = next_block.select_one("h3, strong")
            sub_topic = sub_head.get_text(strip=True) if sub_head else outer_topic
            if sub_head:
                print(f"   SUB TOPIC: {sub_topic}")

            links = next_block.select("a")
            for link in links:
                href = link.get("href") or link.get("data-file") or link.get("data-href")
                if not href:
                    continue
                topic_full = f"{outer_topic} - {sub_topic}" if sub_topic else outer_topic
                process_pdf(link, country_cfg, topic_full, country_cfg["url"])

            next_block = next_block.find_next_sibling()
