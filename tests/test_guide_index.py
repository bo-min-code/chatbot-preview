import tempfile
import unittest
from pathlib import Path

import chromadb

from lib.guide_index import COLLECTION_NAME, index_ready


class IndexReadinessTest(unittest.TestCase):
    def test_missing_empty_and_populated_collection(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "chroma"
            self.assertFalse(index_ready(directory))
            self.assertFalse(directory.exists())

            with chromadb.PersistentClient(path=str(directory)) as client:
                self.assertFalse(index_ready(directory))
                self.assertEqual(client.count_collections(), 0)

                collection = client.create_collection(COLLECTION_NAME)
                self.assertFalse(index_ready(directory))
                collection.add(ids=["example"], embeddings=[[1.0, 0.0]])
                self.assertTrue(index_ready(directory))
