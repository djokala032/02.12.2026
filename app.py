
import streamlit as st
from transformers import pipeline

st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖"
)

st.title("🤖 My AI Chatbot")
st.caption("AI асистент без API")

@st.cache_resource
def load_model():
    return pipeline(
        "text-generation",
        model="Qwen/Qwen2.5-0.5B-Instruct"
    )

with st.spinner("Зареждане на AI модела..."):
    chatbot = load_model()

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("🗑️ Изчисти чата"):
    st.session_state.messages = []
    st.rerun()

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

    history = [
        {"role": "system", "content": "Ти си полезен AI асистент. Отговаряй на български."}
    ]

    history += st.session_state.messages[-10:]

    with st.chat_message("assistant"):
        with st.spinner("Мисля..."):
            try:
                result = chatbot(
                    history,
                    max_new_tokens=150,
                    do_sample=True,
                    temperature=0.7,
                    return_full_text=False
                )

                answer = result[0]["generated_text"]

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"Грешка: {e}")

