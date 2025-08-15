from django.shortcuts import render, redirect
from news.models import Headline
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
import requests
import concurrent.futures


def fetch_article_metadata(link):
    try:
        response = requests.get(link, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")
        desc = soup.find("meta", property="og:description")
        date = soup.find("meta", property="article:published_time")
        return {
            "link": link,
            "description": desc["content"] if desc else "",
            "published_at": date["content"] if date else None
        }
    except Exception as e:
        print(f"Error fetching metadata for {link}: {e}")
        return {"link": link, "description": "", "published_at": None}



def scrape(request, name):
    Headline.objects.filter(category=name).delete()

    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")

    service = Service("chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=options)

    try:
        url = f"https://www.theonion.com/{name}"
        driver.get(url)

        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.TAG_NAME, "article"))
        )

        soup = BeautifulSoup(driver.page_source, "html.parser")
        articles = soup.find_all("article")
        print(f"Found {len(articles)} articles in category '{name}'")

    finally:
        driver.quit()

    articles_data = []
    for article in articles:
        title_tag = article.find("h2")
        link_tag = article.find("a", href=True)
        image_tag = article.find("img")

        if not (title_tag and link_tag and image_tag):
            continue

        title = title_tag.get_text(strip=True)
        link = link_tag["href"]
        image = image_tag.get("src") or image_tag.get("data-src")

        if not link.startswith("http"):
            continue

        print(f"Scraping: {title} | {link}")

        articles_data.append({"title": title, "link": link, "image": image})

        if len(articles_data) >= 12:
            break

    if not articles_data:
        print(f"No valid articles found in category '{name}'")

    with concurrent.futures.ThreadPoolExecutor() as executor:
        results = list(executor.map(lambda a: fetch_article_metadata(a["link"]), articles_data))

    for article, meta in zip(articles_data, results):
        Headline.objects.update_or_create(
            url=meta["link"],
            defaults={
                "title": article["title"],
                "image": article["image"],
                "description": meta["description"],
                "published_at": meta["published_at"],
                "category": name,
            }
        )

    return redirect(f"/?category={name}")


def news_list(request):
    category = request.GET.get('category')  # Get selected category from URL
    if category:
        headlines = Headline.objects.filter(category=category).order_by("-id")
    else:
        headlines = Headline.objects.all().order_by("-id")

    context = {
        "object_list": headlines,
        "selected_category": request.GET.get("category", ""),
        "categories": ["latest", "entertainment", "sports", "politics", "opinion", "breaking-news"]
    }
    return render(request, "news/home.html", context)

def reset_news(request):
    Headline.objects.all().delete()
    return redirect("/")

