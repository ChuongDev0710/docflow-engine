
import requests

BASE_URL = "https://support.optisigns.com"
ARTICLES_URL = f"{BASE_URL}/api/v2/help_center/en-us/articles.json"


def fetch_articles(limit: int = 50) -> list[dict]:
    articles = []
    url = ARTICLES_URL

    while url and len(articles) < limit:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        data = response.json()

        articles.extend(data.get("articles", []))

        url = data.get("next_page")

    return articles[:limit]

def fetch_article(article_id: int) -> dict:
    url = f"{BASE_URL}/api/v2/help_center/en-us/articles/{article_id}.json"

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    return response.json()["article"]
    
if __name__ == "__main__":
    articles = fetch_articles(50)

    print(f"Total articles fetched: {len(articles)}")

    for article in articles:
        print(f"[{article['id']}] {article['title']}")
