
import os
import hashlib

from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY") or os.getenv("API_KEY"))

VECTOR_STORE_ID = os.environ["VECTOR_STORE_ID"]
ARTICLES_DIR = Path("data/articles")


def upload_article(file_path: Path):
    content_hash = hashlib.sha256(
        file_path.read_bytes()
    ).hexdigest()

    result = client.vector_stores.files.upload_and_poll(
        vector_store_id=VECTOR_STORE_ID,
        file=file_path,
        attributes={
            "article_id": file_path.stem,
            "content_hash": content_hash
        }
    )

    return result


def upload_all_articles():
    files = sorted(ARTICLES_DIR.glob("*.md"))

    existing_files = list(
        client.vector_stores.files.list(
            vector_store_id=VECTOR_STORE_ID
        )
    )

    existing_ids = {
        (item.attributes or {}).get("article_id")
        for item in existing_files
        if item.status == "completed"
    }

    completed = 0
    failed = 0
    skipped = 0

    print(f"Found {len(files)} Markdown files")

    for file_path in files:
        if file_path.stem in existing_ids:
            skipped += 1
            print(f"Skipped: {file_path.name}")
            continue

        result = upload_article(file_path)

        if result.status == "completed":
            completed += 1
            print(f"Uploaded: {file_path.name}")
        else:
            failed += 1
            print(f"Failed: {file_path.name} - {result.last_error}")

    print("\n--- Upload Summary ---")
    print(f"Completed: {completed}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    upload_all_articles()
