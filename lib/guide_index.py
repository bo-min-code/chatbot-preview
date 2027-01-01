from pathlib import Path

import chromadb
from chromadb.errors import NotFoundError

PROJECT_DIR = Path(__file__).resolve().parents[1]
INDEX_DIR = PROJECT_DIR / "chroma"
COLLECTION_NAME = "chroma-guide001"


def index_ready(directory=INDEX_DIR):
    if not (directory / "chroma.sqlite3").is_file():
        return False
    with chromadb.PersistentClient(path=str(directory)) as client:
        try:
            collection = client.get_collection(COLLECTION_NAME)
        except NotFoundError:
            return False
        return collection.count() > 0
