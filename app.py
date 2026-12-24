import streamlit as st
from rag import load_vector_database, ask_question

st.set_page_config(page_title="ZARPOSH AI Assistant", page_icon="💎", layout="wide")
st.markdown("<h1 style='color: #25243A;'>How can I help you today? ✨</h1>", unsafe_allow_html=True)

try:
    api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    st.error("Groq API key is missing. Please add GROQ_API_KEY in Streamlit Secrets.")
    st.stop()

try:
    index, chunks = load_vector_database()
except Exception as error:
    st.error(f"Could not load the knowledge base: {error}")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask about your brand policies...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        answer, sources = ask_question(prompt, api_key, index, chunks)
        st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})