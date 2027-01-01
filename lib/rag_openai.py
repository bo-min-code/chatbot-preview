from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, FewShotChatMessagePromptTemplate
from langchain_classic.chains import create_history_aware_retriever, create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory

from lib.guide_index import COLLECTION_NAME, INDEX_DIR
from lib.sample import fewshot_examples

import io
import logging

# 로그 생성
logger = logging.getLogger(__name__)

# 로그의 레벨
logger.setLevel(logging.INFO)

# log 출력 형식
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# log를 파일에 출력
file_handler = logging.FileHandler("03_chatbot.log")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# # log를 Stream에 출력
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
logger.addHandler(stream_handler)

# Session Store
# human input과 AI Answer 를 저장하는 객체임.
session_store = {}

# Session Store에 해당하는 session_id값이 있으면 있는 dictionary반환 없으면, 생성.
def get_session_history(session_id: str) -> BaseChatMessageHistory:
    if session_id not in session_store:
        session_store[session_id] = ChatMessageHistory()
    return session_store[session_id]

# Vector Store Retriever
def get_retriever():
    EMBEDDING = OpenAIEmbeddings(model='text-embedding-3-large')
        
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=EMBEDDING,
        persist_directory=str(INDEX_DIR),
        create_collection_if_not_exists=False,
        # other params...
    )

    retriever = vector_store.as_retriever(search_type="mmr", search_kwargs={'k': 5, 'lambda_mult': 0.25})

    return retriever

def get_history_retriever(retriever):
    llm = get_llm()
    
    contextualize_q_system_prompt = (
        "Users can answer questions using Korean by referring to documents in English."
        "Given a chat history and the latest user question "
        "which might reference context in the chat history, "
        "formulate a standalone question which can be understood "
        "without the chat history. Do NOT answer the question, "
        "just reformulate it if needed and otherwise return it as is."
    )

    contextualize_q_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", contextualize_q_system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )
    
    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_q_prompt
    )

    return history_aware_retriever


def get_llm(model='gpt-4o'):
    llm = ChatOpenAI(model=model)
    return llm


def get_rag_chain(retriever):
    llm = get_llm()

    example_prompt = ChatPromptTemplate.from_messages(
        [
            ("human", "{input}"),
            ("ai", "{answer}"),
        ]
    )

    few_shot_prompt = FewShotChatMessagePromptTemplate(
        example_prompt=example_prompt,
        examples=fewshot_examples,
    )

    system_prompt = (
        "You are a software architecture expert."
        "Please answer user questions using the context provided below and if you do not know the answer, please answer that you do not know"
        "Please answer in Korean"
        "\n\n"
        "{context}"
    )
    
    qa_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            few_shot_prompt,
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
        ]
    )

    history_aware_retriever = get_history_retriever(retriever)

    question_answer_chain = create_stuff_documents_chain(llm, qa_prompt)

    rag_chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)
    
    conversational_rag_chain = RunnableWithMessageHistory(
        rag_chain,
        get_session_history,
        input_messages_key="input",
        history_messages_key="chat_history",
        output_messages_key="answer",
    )
    
    return conversational_rag_chain


def get_ai_response(user_message, user_session_id):
    # 문서 찾아오기.
    retriever = get_retriever()

    rag_chain = get_rag_chain(retriever)

    ai_response = rag_chain.invoke(
        {
            "input": user_message
        },
        config={
            "configurable": {"session_id": user_session_id}
        },
    )

    logger.info(f"session_id : {user_session_id}")

    # 문서 출처를 찾기위해, metadata 항목 순회.
    retrieverresult = ai_response["context"]
    metadata_list = [retrieverresult[i].metadata["source"] for i in range(len(retrieverresult))]
    cutofflist = dict.fromkeys(metadata_list)
    unique_metadata_list = list(cutofflist)
    
    # 문서 출처를 답변 마지막에 추가.
    final_response = str(ai_response["answer"]) + "\n\n" + str(unique_metadata_list)
    final_response_stream = io.StringIO(final_response)

    return final_response_stream