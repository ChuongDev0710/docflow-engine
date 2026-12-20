
import hashlib

from pathlib import Path
from src.uploader import client, VECTOR_STORE_ID, upload_article


def get_remote_files():
    return list(
        client.vector_stores.files.list(
            vector_store_id=VECTOR_STORE_ID
        )
    )


def sync_articles(file_paths: list[Path]):
    remote_files = get_remote_files()

    existing = {}

    for remote in remote_files:
        attributes = remote.attributes or {}
        article_id = attributes.get("article_id")

        if article_id:
            existing.setdefault(article_id, []).append(remote)

    added = 0
    updated = 0
    skipped = 0
    failed = 0

    for file_path in file_paths:
        article_id = file_path.stem

        content_hash = hashlib.sha256(
            file_path.read_bytes()
        ).hexdigest()

        old_files = existing.get(article_id, [])

        try:
            unchanged = next(
                (
                    item for item in old_files
                    if item.status == "completed"
                    and (item.attributes or {}).get("content_hash")
                    == content_hash
                ),
                None
            )

            if unchanged:
                current_file = unchanged
            else:
                current_file = upload_article(file_path)

                if current_file.status != "completed":
                    raise RuntimeError(
                        f"Indexing failed: {current_file.last_error}"
                    )

            # Remove outdated versions only after
            # a valid version is available.
            for old in old_files:
                if old.id != current_file.id:
                    client.vector_stores.files.delete(
                        old.id,
                        vector_store_id=VECTOR_STORE_ID
                    )

            if unchanged:
                skipped += 1
                print(f"Skipped: {file_path.name}")

            elif old_files:
                updated += 1
                print(f"Updated: {file_path.name}")

            else:
                added += 1
                print(f"Added: {file_path.name}")

        except Exception as error:
            failed += 1
            print(f"Failed: {file_path.name} - {error}")

    print("\n--- Sync Summary ---")
    print(f"Added: {added}")
    print(f"Updated: {updated}")
    print(f"Skipped: {skipped}")
    print(f"Failed: {failed}")

    if failed:
        raise RuntimeError("Some articles failed to sync")
