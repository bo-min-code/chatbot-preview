import logging
from uuid import uuid4

import chromadb

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import Docx2txtLoader
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from lib.guide_index import COLLECTION_NAME, INDEX_DIR, PROJECT_DIR


def main():
    inputs = sorted(
        path for path in (PROJECT_DIR / "words").glob("*")
        if path.is_file() and path.suffix.lower() == ".docx" and not path.name.startswith("~$")
    )
    if not inputs:
        raise SystemExit("words에 변환된 DOCX가 없습니다. 기존 색인을 유지합니다. PDF 변환 단계를 먼저 실행하세요.")

    load_dotenv(PROJECT_DIR / ".env")
    splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
    name = f"{COLLECTION_NAME}-{uuid4().hex}"
    pointer = INDEX_DIR / f"{name}.tmp"
    embeddings = OpenAIEmbeddings(model="text-embedding-3-large")
    with chromadb.PersistentClient(path=str(INDEX_DIR)) as client:
        collection = client.create_collection(name)
        try:
            store = Chroma(client=client, collection_name=name, embedding_function=embeddings)
            saved_files = saved_chunks = 0
            for path in inputs:
                chunks = Docx2txtLoader(str(path)).load_and_split(text_splitter=splitter)
                if not chunks:
                    continue
                for chunk in chunks:
                    chunk.metadata["source"] = f"words/{path.name}"
                ids = [f"{path.name}_{i}" for i in range(len(chunks))]
                store.add_documents(documents=chunks, ids=ids)
                saved_files += 1
                saved_chunks += len(chunks)

            if not saved_chunks or collection.count() != saved_chunks:
                raise SystemExit("색인할 텍스트가 없거나 저장이 불완전합니다. 기존 색인을 유지합니다.")
            pointer.write_text(name, encoding="ascii")
            pointer.replace(INDEX_DIR / "active-collection")
        except (Exception, SystemExit):
            client.delete_collection(name)
            pointer.unlink(missing_ok=True)
            raise
    logging.info("색인 완료: 파일 %d개, 문서 조각 %d개", saved_files, saved_chunks)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        handlers=[logging.FileHandler("02_wordfileIntoChroma.log"), logging.StreamHandler()],
    )
    main()
