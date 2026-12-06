import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from openai import AuthenticationError, OpenAIError, RateLimitError


def get_api_key():
    load_dotenv(Path(__file__).with_name(".env"))
    if api_key := os.getenv("OPENAI_API_KEY"):
        return api_key
    try:
        return st.secrets.get("OPENAI_API_KEY")
    except FileNotFoundError:
        return None


def write_poem(subject, api_key):
    poet = ChatOpenAI(
        model="gpt-4o-mini", api_key=api_key, max_tokens=600, timeout=30, max_retries=1
    )
    result = poet.invoke([
        ("system", "당신은 한국어 시인입니다. 사용자가 건넨 주제로 짧은 창작시 한 편을 쓰세요. "
                   "첫 줄은 제목으로 쓰고, 한 줄을 비운 뒤 시를 시작하세요. "
                   "연과 행을 줄바꿈으로 구분하고, 마크다운 기호나 해설은 생략하세요."),
        ("human", subject),
    ])
    return result.content.strip()


def main():
    st.set_page_config(page_title="인공지능 시인 · AI Poet", page_icon="🖋️")
    st.title("인공지능 시인")
    with st.form("poem_form"):
        subject = st.text_input(
            "시의 주제를 입력해주세요.", placeholder="비가 그친 뒤의 정류장", max_chars=100
        ).strip()
        submitted = st.form_submit_button("시 작성", type="primary")

    if submitted:
        if not subject:
            st.warning("시의 주제를 한 글자 이상 입력해 주세요.")
        elif not (api_key := get_api_key()):
            st.error("시를 쓰려면 앱 설정에 OPENAI_API_KEY를 등록해 주세요.")
        else:
            try:
                with st.spinner("시를 쓰고 있어요…"):
                    poem = write_poem(subject, api_key)
                if poem:
                    st.session_state["last_poem"] = (subject, poem)
                else:
                    st.warning("빈 응답을 받았어요. ‘시 작성’을 다시 눌러 주세요.")
            except AuthenticationError:
                st.error("API 키 인증에 실패했어요. 앱 설정에서 키를 확인해 주세요.")
            except RateLimitError:
                st.error("API 사용 한도에 도달했어요. 잠시 후 다시 시도하거나 사용 한도를 확인해 주세요.")
            except OpenAIError:
                st.error("시를 받아오지 못했어요. 잠시 후 다시 시도해 주세요.")

    if "last_poem" in st.session_state:
        last_subject, poem = st.session_state["last_poem"]
        st.divider()
        st.caption(f"시의 주제 · {last_subject}")
        st.text(poem)


if __name__ == "__main__":
    main()
