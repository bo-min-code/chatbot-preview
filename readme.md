공개용 초안입니다. 사용 전 프로젝트 루트에 docs와 words 폴더를 만들고, docs에 사용할 PDF를 넣으세요. .env.example을 .env로 복사하고 자신의 키를 입력하세요. 문서 본문은 임베딩 및 답변 생성 시 OpenAI API로 전송됩니다.

# 하나씩 테스트.

## 1. PDF 파일 Word로 변환
##
```cmd

python -m venv venv
./venv/Scripts/activate.ps1
python.exe -m pip install --upgrade pip
pip install pywin32
python 01_pdf2word.py
```
#### 동작 배경 : `Microsoft word`로 PDF 파일을 열어 docx 파일로 `다른이름으로 저장" 하는 기능을 여러번 반복 수행
#### 실행 조건 : 
####            0) windows 컴퓨터이고, Microsoft Word 설치 되어있어야함.
####            1) "docs" 폴더에 "*.pdf" 로 된 파일 존재.
####            2) 비어있는 "words" 폴더
####
### 
 


## 2. Word파일 `Chroma`에 임베딩해서 저장.
# 02 Word into Chroma
##
```cmd

python -m venv venv
./venv/Scripts/activate.ps1
python.exe -m pip install --upgrade pip
pip install langchain_openai langchain_chroma langchain_community langchain_text_splitters python-dotenv docx2txt
python 02_wordfileIntoChroma.py

```
#### 동작 배경 : docx 파일을 chunk로(1500자) 잘라서 임베딩 후 `Chroma`에 넣음
#### 실행 조건 : 
####            1) `docs` 폴더에 `*.docx` 로 된 파일 존재
####            2) `chroma`폴더가 이미 있을 경우 데이터 중복으로 들어갈 수 있음. 충돌 날 가능성 있으므로 `chroma`폴더 삭제 후 실행 추천
####            3) `chroma` 중복 key 판별은 `ids` 항목임 (`filename + index`)
####
###
 


## 3. RAG Chatbot 실행
##
```cmd

python -m venv venv
./venv/Scripts/activate.ps1
python.exe -m pip install --upgrade pip
pip install langchain langchain_core langchain_community langchain_chroma langchain_core langchain_openai streamlit python-dotenv

# streamlit run 03_chatbot.py

```
#### 동작 배경 : streamlit 프로그램으로 입력받은 사용자 질문을 `GPT-4o` 모델이 대답.
#### 실행 조건 : 
####            1) `chroma`폴더에 사전 준비된 문서가 있어야함. 없을 경우 `02_wordfileIntoChroma` 프로그램을 실행.
####
####
###

----------------------------------
<br/>
<br/>
<br/>
<br/>
<br/>

# 전체 테스트
## 프로젝트 가상 머신 설정 venv
```cmd
python.exe -m venv venv 
./venv/Scripts/activate.ps1
```

## 전체 테스트를 위한 all pip install 전체 (venv)상태에서 실행
```cmd
python.exe -m pip install --upgrade pip

### 설치 대략 10분?(Mobile 1Mbps)
pip install pywin32 langchain_text_splitters docx2txt langchain langchain_core langchain_community langchain_chroma langchain_core langchain_openai streamlit python-dotenv
```

## 1. PDF 파일 Word로 변환
```cmd
### 대충 5분
python 01_pdf2word.py
```
  

## 2. Word파일 `Chroma`에 임베딩해서 저장.
### 대충 2분
```cmd
python 02_wordfileIntoChroma.py
```

## 3. RAG Chatbot 실행
```cmd 
streamlit run 03_chatbot.py 
```