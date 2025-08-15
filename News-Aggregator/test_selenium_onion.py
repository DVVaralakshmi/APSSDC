from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import time

# Setup headless Chrome
options = Options()
options.add_argument("--headless")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")

service = Service("chromedriver.exe")
driver = webdriver.Chrome(service=service, options=options)

# Load the Onion latest page
url = "https://www.theonion.com/latest"
driver.get(url)
time.sleep(5)  # wait for full JavaScript load

soup = BeautifulSoup(driver.page_source, "html.parser")
driver.quit()

# Target <article> tags instead of <a>
articles = soup.find_all("article")

print(f"\nFound {len(articles)} articles:\n")

for i, article in enumerate(articles[:5]):
    title_tag = article.find("h2")
    link_tag = article.find("a", href=True)

    if not title_tag or not link_tag:
        continue

    title = title_tag.get_text(strip=True)
    link = link_tag["href"]

    print(f"{i+1}. {title} → {link}")
