
import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 My AI Chatbot")
st.caption("Твоят личен AI асистент")

api_key = st.secrets["OPENAI_API_KEY"]
client = OpenAI(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("🗑️ Изчисти чата"):
    st.session_state.messages = []
    st.rerun()

st.sidebar.title("Настройки")
st.sidebar.write("AI Chatbot")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Напиши съобщение...")

if prompt:
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Мисля..."):
            try:
                response = client.responses.create(
                    model="gpt-6",
                    instructions="Ти си полезен AI асистент. Отговаряй на български, когато потребителят пише на български.",
                    input=st.session_state.messages
                )

                answer = response.output_text
                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"Грешка: {e}")
