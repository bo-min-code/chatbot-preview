from dotenv import load_dotenv
from openai import APIError, AuthenticationError, OpenAIError
import streamlit as st

from lib.guide_index import PROJECT_DIR, index_ready
from lib.rag_openai import get_ai_response

load_dotenv(PROJECT_DIR / ".env")
st.set_page_config(page_title="챗봇", page_icon="🤖")
st.title("🤖 챗봇")

if not index_ready():
    st.warning("문서 색인이 준비되지 않았습니다. 02_wordfileIntoChroma.py를 먼저 실행하세요.")
    st.stop()

messages = st.session_state.setdefault("message_list", [])
for i, message in enumerate(messages):
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message.get("status") == "failed":
            st.error(message["error"])
            if st.button("다시 시도", key=f"retry-{i}"):
                message["status"] = "pending"

    if message.get("status") == "pending":
        # 성공한 이전 문답만 모델에 전달한다. 실패한 질문은 재시도 시 한 번만 보낸다.
        history = []
        for j, previous in enumerate(messages[:i]):
            if previous["role"] == "ai" and j and messages[j - 1]["role"] == "user":
                history.extend([("human", messages[j - 1]["content"]), ("ai", previous["content"])])
        with st.spinner("답변 생성 중"):
            try:
                answer = get_ai_response(message["content"], history)
            except AuthenticationError:
                error = "인증에 실패했습니다. API 키를 확인한 뒤 다시 시도하세요."
            except APIError:
                error = "API 요청에 실패했습니다. 잠시 후 다시 시도하세요."
            except OpenAIError:
                error = "API 설정을 확인한 뒤 다시 시도하세요."
            else:
                message["status"] = "complete"
                messages.insert(i + 1, {"role": "ai", "content": answer})
                st.rerun()
            message.update(status="failed", error=error)
        st.rerun()

if question := st.chat_input(placeholder="질문을 입력해주세요!"):
    messages.append({"role": "user", "content": question, "status": "pending"})
    st.rerun()
