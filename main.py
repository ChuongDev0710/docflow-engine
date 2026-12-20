
from src.scraper import fetch_articles, fetch_article
from src.converter import save_article
from src.sync import sync_articles, get_remote_files
from src.chunking import estimate_chunks


def main():
    articles = {
        article["id"]: article
        for article in fetch_articles(limit=50)
    }

    tracked_ids = {360051014713}

    for remote in get_remote_files():
        article_id = (remote.attributes or {}).get("article_id")

        if article_id:
            tracked_ids.add(int(article_id))

    for article_id in tracked_ids:
        if article_id not in articles:
            articles[article_id] = fetch_article(article_id)

    file_paths = []

    for article in articles.values():
        file_path = save_article(article)
        file_paths.append(file_path)

    print(f"Scraped {len(file_paths)} articles")

    sync_articles(file_paths)

    # Chunk statistics
    estimated_chunks = sum(
        estimate_chunks(path) for path in file_paths
    )

    print(f"Total files: {len(file_paths)}")
    print(f"Estimated corpus chunks: {estimated_chunks}")


if __name__ == "__main__":
    main()
