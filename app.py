import streamlit as st

from rag import (
    load_vector_database,
    ask_question
)

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(

    page_title="ZARPOSH AI Assistant",

    page_icon="💎",

    layout="wide",

    initial_sidebar_state="expanded"

)

# ----------------------------------
# CUSTOM CSS
# ----------------------------------

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap'
);

html, body, [class*="css"] {

    font-family: 'DM Sans', sans-serif;

}

.stApp {

    background: #F8F8FC;

}

section[data-testid="stSidebar"] {

    background: #FFFFFF;

    border-right: 1px solid #ECECF3;

}

.main-title {

    font-size: 35px;

    font-weight: 700;

    color: #25243A;

    letter-spacing: -1.5px;

}

.subtitle {

    color: #85849A;

    font-size: 15px;

    margin-bottom: 25px;

}

.brand-logo {

    font-size: 25px;

    font-weight: 700;

    color: #9875CA;

    letter-spacing: 2px;

}

.status-card {

    background: #F1ECFA;

    padding: 15px;

    border-radius: 14px;

    margin-top: 15px;

    color: #5F4B83;

    font-size: 13px;

}

.question-card {

    background: white;

    border: 1px solid #ECECF3;

    border-radius: 15px;

    padding: 15px;

}

div[data-testid="stChatMessage"] {

    background: white;

    border: 1px solid #ECECF3;

    border-radius: 16px;

    padding: 15px;

    margin-bottom: 12px;

}

.stButton > button {

    border-radius: 12px;

    border: 1px solid #E5E0F0;

    background: white;

    color: #55446E;

    font-weight: 600;

    min-height: 42px;

    transition: 0.2s;

}

.stButton > button:hover {

    background: #F1ECFA;

    border-color: #A88BD2;

    color: #5C408B;

}

.stChatInput textarea {

    border-radius: 15px;

}

.source-box {

    background: #F4F1FA;

    border-left: 3px solid #9875CA;

    border-radius: 8px;

    padding: 12px;

    margin-top: 10px;

    font-size: 13px;

    color: #5E5870;

}

.small-text {

    color: #9290A3;

    font-size: 12px;

}

</style>
""", unsafe_allow_html=True)

# ----------------------------------
# SIDEBAR
# ----------------------------------

with st.sidebar:

    st.markdown(
        '<div class="brand-logo">✦ ZARPOSH</div>',
        unsafe_allow_html=True
    )

    st.caption("AI POLICY ASSISTANT")

    st.divider()

    st.markdown("### ✨ Your assistant")

    st.write(
        "Ask questions about our official brand policies."
    )

    st.markdown(
        """
        <div class="status-card">
        ● AI Policy Assistant<br>
        Answers grounded in your PDF documents
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### 📚 Knowledge base")

    st.write("Six sample policy categories")

    st.caption("• Orders and payments")
    st.caption("• Shipping and delivery")
    st.caption("• Returns and exchanges")
    st.caption("• Warranty and repairs")
    st.caption("• Customer privacy")
    st.caption("• Customer support")

    st.divider()

    if st.button(
        "🗑️ Clear conversation",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

    st.markdown("---")

    st.caption("Powered by Groq + FAISS + Streamlit")

    st.caption("ZARPOSH JEWELLERS © 2026")

# ----------------------------------
# MAIN HEADER
# ----------------------------------

st.markdown(
    '<div class="main-title">How can I help you today? ✨</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your personal brand policy assistant. '
    'Ask anything about orders, delivery, returns and more.</div>',
    unsafe_allow_html=True
)

# ----------------------------------
# API KEY VALIDATION
# ----------------------------------

try:

    api_key = st.secrets["GROQ_API_KEY"]

    if not api_key:

        st.error(
            "GROQ_API_KEY is empty. Add your API key to Streamlit Secrets."
        )

        st.stop()

except Exception:

    st.error(
        "Groq API key is missing. "
        "Please add GROQ_API_KEY in Streamlit Secrets."
    )

    st.stop()

# ----------------------------------
# LOAD DATABASE
# ----------------------------------

try:

    index, chunks = load_vector_database()

except FileNotFoundError as error:

    st.error(f"Missing application files: {error}")

    st.info(
        "Make sure index.faiss and chunks.json "
        "are present in the project directory."
    )

    st.stop()

except Exception as error:

    st.error(
        f"Could not load the knowledge base: {error}"
    )

    st.stop()

# ----------------------------------
# SESSION STATE
# ----------------------------------

if "messages" not in st.session_state:

    st.session_state.messages = []

# ----------------------------------
# SUGGESTED QUESTIONS
# ----------------------------------

if not st.session_state.messages:

    st.markdown("### 💬 Suggested questions")

    questions = [

        "How many days does delivery take?",

        "What is the return policy?",

        "How long is the warranty?",

        "What are your customer support hours?"

    ]

    columns = st.columns(2)

    for i, question in enumerate(questions):

        with columns[i % 2]:

            if st.button(
                question,
                key=f"suggestion_{i}",
                use_container_width=True
            ):

                st.session_state.pending_question = question

                st.rerun()

# ----------------------------------
# DISPLAY CHAT HISTORY
# ----------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            sources = message.get("sources", [])

            if sources:

                st.markdown("**📚 Sources**")

                unique_sources = {}

                for source in sources:

                    key = (
                        source["file_name"],
                        source["page_number"]
                    )

                    unique_sources[key] = source

                for source in unique_sources.values():

                    st.markdown(
                        f"""
                        <div class="source-box">
                        📄 <b>{source['file_name']}</b><br>
                        📍 Page {source['page_number']}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

# ----------------------------------
# QUESTION INPUT
# ----------------------------------

prompt = st.chat_input(
    "Ask about your brand policies..."
)

if "pending_question" in st.session_state:

    prompt = st.session_state.pop(
        "pending_question"
    )

# ----------------------------------
# GENERATE RESPONSE
# ----------------------------------

if prompt:

    st.session_state.messages.append({

        "role": "user",

        "content": prompt

    })

    with st.chat_message("user"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner(
            "Searching your policy documents..."
        ):

            try:

                answer, sources = ask_question(

                    prompt,

                    api_key,

                    index,

                    chunks

                )

                st.markdown(answer)

                if sources:

                    st.markdown("**📚 Sources**")

                    unique_sources = {}

                    for source in sources:

                        key = (
                            source["file_name"],
                            source["page_number"]
                        )

                        unique_sources[key] = source

                    for source in unique_sources.values():

                        st.markdown(
                            f"""
                            <div class="source-box">
                            📄 <b>{source['file_name']}</b><br>
                            📍 Page {source['page_number']}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer,

                    "sources": sources

                })

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )
