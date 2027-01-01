import os
import glob
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_community.document_loaders import Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
import logging


# python -m venv venv
# ./venv/Scripts/activate.ps1
# python.exe -m pip install --upgrade pip
# pip install langchain_openai langchain_chroma langchain_community langchain_text_splitters python-dotenv docx2txt

# .env 파일 읽기
load_dotenv()

# 로그 생성
log = logging.getLogger()

# 로그의 레벨
log.setLevel(logging.INFO)
# log 출력 형식
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
# log를 파일에 출력
file_handler = logging.FileHandler("02_wordfileIntoChroma.log")
file_handler.setFormatter(formatter)
log.addHandler(file_handler)

# log를 Stream에 출력
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
log.addHandler(stream_handler)


TEXT_SPLITTER = RecursiveCharacterTextSplitter(
    chunk_size=1500,
    chunk_overlap=200,
)

# RDB 테이블명과 같은 개념
CHROMA_DIRECTORY_NAME = "./chroma"
COLLECTION_NAME = 'chroma-guide001' # index 가이드 라인
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
EMBEDDING = OpenAIEmbeddings(model='text-embedding-3-large')

vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=EMBEDDING,
    persist_directory=CHROMA_DIRECTORY_NAME,
    # other params...
)

WORD_FILE_DIRECTORY_NAME = './words/'
# words 디렉토리에 있는 파일들 목록
WORD_FILE_LIST = [filepath.split('\\')[-1] for idx, filepath in enumerate(glob.glob(f"{WORD_FILE_DIRECTORY_NAME}*"))]

### 디렉토리 순회 for문
for file_idx, filename in enumerate(WORD_FILE_LIST):
    filefullpath = WORD_FILE_DIRECTORY_NAME + filename
    log.info(filefullpath)
    # Docx File Loader
    loader = Docx2txtLoader(filefullpath)
    # Spliter 1500글자씩 자름.
    document_list = loader.load_and_split(text_splitter=TEXT_SPLITTER)
    # IDS 항목이 필요해서 Filename + idx값 부여.
    ids = [f"{filename}_{x_idx}" for x_idx, x in enumerate(document_list)]
    # Word data into Chroma DB
    vector_store.add_documents(documents=document_list, ids=ids)


log.info("정상 종료")