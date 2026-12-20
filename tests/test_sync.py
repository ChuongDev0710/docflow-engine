
import unittest
import hashlib

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from src.sync import sync_articles


class TestDeltaSync(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.file = Path(self.temp_dir.name) / "123.md"
        self.file.write_text(
            "Article content",
            encoding="utf-8"
        )

    @patch("src.sync.upload_article")
    @patch("src.sync.get_remote_files")
    def test_added_article(self, remote, upload):
        remote.return_value = []

        upload.return_value = SimpleNamespace(
            id="file_new",
            status="completed"
        )

        sync_articles([self.file])

        upload.assert_called_once_with(self.file)

    @patch("src.sync.upload_article")
    @patch("src.sync.get_remote_files")
    def test_unchanged_article(self, remote, upload):
        content_hash = hashlib.sha256(
            self.file.read_bytes()
        ).hexdigest()

        remote.return_value = [
            SimpleNamespace(
                id="file_old",
                status="completed",
                attributes={
                    "article_id": "123",
                    "content_hash": content_hash
                }
            )
        ]

        sync_articles([self.file])

        upload.assert_not_called()

    @patch("src.sync.client.vector_stores.files.delete")
    @patch("src.sync.upload_article")
    @patch("src.sync.get_remote_files")
    def test_updated_article(self, remote, upload, delete):
        remote.return_value = [
            SimpleNamespace(
                id="file_old",
                status="completed",
                attributes={
                    "article_id": "123",
                    "content_hash": "old_hash"
                }
            )
        ]

        upload.return_value = SimpleNamespace(
            id="file_new",
            status="completed"
        )

        sync_articles([self.file])

        upload.assert_called_once_with(self.file)
        delete.assert_called_once()


if __name__ == "__main__":
    unittest.main()
