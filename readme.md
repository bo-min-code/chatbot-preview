# Chatbot Preview

PDF 매뉴얼을 DOCX로 변환하고 Chroma에 색인한 뒤 Streamlit에서 한국어로 질문할 수 있습니다. 문서 본문은 임베딩과 답변 생성 시 OpenAI API로 전송됩니다.

## 설치와 로컬 키 설정

프로젝트 루트에서 Python 3.13 가상환경을 만들고 의존성을 설치합니다. PDF 변환에는 Windows와 Microsoft Word가 필요합니다. 준비된 DOCX가 있으면 변환 단계를 건너뛸 수 있습니다.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

macOS 또는 Linux에서는 가상환경을 만든 뒤 다음 명령을 사용합니다.

```sh
. .venv/bin/activate
python -m pip install -r requirements.txt
(umask 077; test -e .env || cp .env.example .env)
chmod 600 .env
```

로컬 사용자만 접근 가능한 폴더에서 작업하고, .env의 OPENAI_API_KEY에 본인의 키를 입력하세요. 저장소에는 빈 .env.example만 포함합니다. ZIP으로 공유할 때에는 현재 커밋의 공개 파일만 담도록 다음 명령을 사용하세요.

```sh
git archive -o chatbot-preview.zip HEAD
```

## 실행

1. 프로젝트 루트에 docs와 words 폴더를 만듭니다. PDF는 docs에 넣고 Windows에서 `python 01_pdf2word.py`를 실행합니다. 기존 DOCX는 words에 바로 넣습니다.
2. `python 02_wordfileIntoChroma.py`로 words의 DOCX를 chroma에 색인합니다. 완료 로그에서 저장된 파일과 조각 수를 확인합니다.
3. `python -m streamlit run 03_chatbot.py`로 챗봇을 엽니다. 인덱스가 없거나 비어 있으면 화면에 색인 안내가 표시됩니다.

## 로컬 확인

`python -m unittest discover -s tests`로 키 없이 색인 상태 검사를 실행합니다.

재색인은 매번 새 컬렉션을 만들고 저장된 조각 수를 확인한 뒤 검색 대상을 전환합니다. 입력이 비었거나 도중에 실패하면 직전 색인이 계속 사용됩니다. 첫 전환 전에는 기존 chroma-guide001 컬렉션을 사용합니다. 이미 진행 중인 검색을 위해 이전 컬렉션은 디스크에 보관되므로 재색인할 공간을 확보하세요.

API 요청에 실패하면 해당 질문 아래의 ‘다시 시도’를 누를 수 있습니다. 재시도에는 그 질문보다 앞선 성공한 문답만 사용됩니다.
