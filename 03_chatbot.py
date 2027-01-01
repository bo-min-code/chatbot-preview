from dotenv import load_dotenv
import streamlit
from streamlit.runtime.scriptrunner import get_script_run_ctx
from lib.guide_index import PROJECT_DIR, index_ready
from lib.rag_openai import get_ai_response

# 환경변수를 불러옴
load_dotenv(PROJECT_DIR / ".env")


def _get_session_id():
    session_id = get_script_run_ctx().session_id
    return session_id

streamlit.set_page_config(page_title="챗봇", page_icon="🤖")
streamlit.title("🤖 챗봇")

if not index_ready():
    streamlit.warning("문서 색인이 준비되지 않았습니다. 02_wordfileIntoChroma.py를 먼저 실행하세요.")
    streamlit.stop()

if 'message_list' not in streamlit.session_state:
    streamlit.session_state.message_list = []

for message in streamlit.session_state.message_list:
    with streamlit.chat_message(message["role"]):
        streamlit.write(message["content"])


if user_question := streamlit.chat_input(placeholder="질문을 입력해주세요!"):
    with streamlit.chat_message("user"):
        streamlit.write(user_question)
    streamlit.session_state.message_list.append({"role": "user", "content": user_question})

    with streamlit.spinner("답변 생성 중"):
        user_session_id = _get_session_id()
        ai_response = get_ai_response(user_question, user_session_id)
        with streamlit.chat_message("ai"):
            ai_message = streamlit.write_stream(ai_response)
            streamlit.session_state.message_list.append({"role": "ai", "content": ai_message})