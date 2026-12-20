
from src.scraper import fetch_articles, fetch_article
from src.converter import save_article


def main():
    articles = fetch_articles(limit=50)

    youtube_id = 360051014713

    if not any(article["id"] == youtube_id for article in articles):
        articles.append(fetch_article(youtube_id))

    for article in articles:
        file_path = save_article(article)
        print(f"Saved: {file_path}")

    print(f"Successfully saved {len(articles)} articles.")


if __name__ == "__main__":
    main()
