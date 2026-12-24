import html

import streamlit as st

from rag import ask_question, load_vector_database

 import inspect
        st.write(inspect.getsourcefile(ask_question))
        st.code(inspect.getsource(ask_question))

st.set_page_config(
    page_title="ZARPOSH AI Assistant",
    page_icon=":material/diamond:",
    layout="wide",
    initial_sidebar_state="auto",
)

# ---------------- Icons (inline SVG for custom HTML) ----------------
PATHS = {
    "gem": '<path d="M6 3h12l4 6-10 12L2 9z"/><path d="M2 9h20M12 21 8 9l3-6M12 21l4-12-3-6"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="m9 12 2 2 4-4"/>',
    "file": '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4M9 13h6M9 17h6"/>',
}


def icon(name, size=20):
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round">{PATHS[name]}</svg>'
    )


# ---------------- Styling ----------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

.stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp button, .stApp textarea {
    font-family: 'DM Sans', sans-serif;
}
.block-container { max-width: 880px; padding-top: 3.5rem; }
section[data-testid="stSidebar"] { background: #fff; border-right: 1px solid #ECECF3; }

.brand { display: flex; align-items: center; gap: 12px; }
.brand-mark {
    display: grid; place-items: center; width: 44px; height: 44px; border-radius: 14px;
    color: #fff; background: linear-gradient(135deg, #9875CA, #5F4B83);
}
.brand-name { font-size: 20px; font-weight: 700; letter-spacing: 3px; color: #3B2F55; }
.brand-sub { font-size: 11px; letter-spacing: 1.5px; color: #9290A3; }

.status-card {
    display: flex; gap: 10px; align-items: center; background: #F1ECFA;
    color: #5F4B83; border-radius: 14px; padding: 14px; font-size: 13px;
}

.hero {
    background: linear-gradient(135deg, #3B2F55, #7C5CBF); color: #fff;
    border-radius: 22px; padding: 30px; margin-bottom: 24px;
    box-shadow: 0 14px 34px rgba(95, 75, 131, .22);
}
.hero-title { font-size: clamp(24px, 4vw, 34px); font-weight: 700; margin: 8px 0 4px; }
.hero-sub { font-size: 15px; opacity: .85; }

.stButton > button {
    border-radius: 14px; border: 1px solid #E5E0F0; background: #fff; color: #55446E;
    min-height: 52px; font-weight: 600; transition: all .2s ease;
}
.stButton > button:hover {
    border-color: #9875CA; background: #F1ECFA; color: #4B3575;
    transform: translateY(-2px); box-shadow: 0 8px 18px rgba(95, 75, 131, .12);
}

/* Chat bubbles */
div[class*="st-key-bubble_"] [data-testid="stChatMessage"] {
    background: #fff; border: 1px solid #ECECF3; border-radius: 18px 18px 18px 4px;
    padding: 14px 16px;
}
div[class*="st-key-bubble_user"] [data-testid="stChatMessage"] {
    flex-direction: row-reverse; width: fit-content; max-width: 80%; margin-left: auto;
    background: #EFE9FA; border-color: #E2D8F5; border-radius: 18px 18px 4px 18px;
}

.source {
    display: inline-flex; align-items: center; gap: 8px; margin: 4px 6px 0 0;
    background: #F4F1FA; border: 1px solid #E2D8F5; border-radius: 999px;
    padding: 6px 12px; font-size: 12px; color: #5E5870;
}

@media (max-width: 640px) {
    .hero { padding: 22px; }
    div[class*="st-key-bubble_user"] [data-testid="stChatMessage"] { max-width: 95%; }
}
</style>
""",
    unsafe_allow_html=True,
)

AVATARS = {"user": ":material/person:", "assistant": ":material/diamond:"}

SUGGESTIONS = [
    (":material/local_shipping:", "How many days does delivery take?"),
    (":material/assignment_return:", "What is the return policy?"),
    (":material/verified_user:", "How long is the warranty?"),
    (":material/support_agent:", "What are your customer support hours?"),
]

CATEGORIES = [
    (":material/payments:", "Orders and payments"),
    (":material/local_shipping:", "Shipping and delivery"),
    (":material/assignment_return:", "Returns and exchanges"),
    (":material/build:", "Warranty and repairs"),
    (":material/lock:", "Customer privacy"),
    (":material/support_agent:", "Customer support"),
]

st.session_state.setdefault("messages", [])


def clear_chat():
    st.session_state.messages = []


def queue_question(question):
    st.session_state.pending_question = question


def show_sources(sources):
    if not sources:
        return
    unique = {(s["file_name"], s["page_number"]) for s in sources}
    chips = "".join(
        f'<span class="source">{icon("file", 14)}'
        f"{html.escape(str(name))}, page {html.escape(str(page))}</span>"
        for name, page in sorted(unique, key=str)
    )
    with st.expander(f"Sources ({len(unique)})", icon=":material/menu_book:"):
        st.markdown(chips, unsafe_allow_html=True)


def show_message(number, message):
    role = message["role"]
    with st.container(key=f"bubble_{role}_{number}"):
        with st.chat_message(role, avatar=AVATARS[role]):
            st.markdown(message["content"])
            show_sources(message.get("sources"))


# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown(
        f'<div class="brand"><div class="brand-mark">{icon("gem", 24)}</div>'
        '<div><div class="brand-name">ZARPOSH</div>'
        '<div class="brand-sub">AI POLICY ASSISTANT</div></div></div>',
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown(
        f'<div class="status-card">{icon("shield", 26)}'
        "<span>Answers are based on our official policy documents</span></div>",
        unsafe_allow_html=True,
    )
    st.markdown("#### Knowledge base")
    for category_icon, label in CATEGORIES:
        st.markdown(f"{category_icon} {label}")
    st.divider()
    st.button(
        "Clear chat",
        icon=":material/delete:",
        width="stretch",
        on_click=clear_chat,
    )
    st.caption("Powered by Groq, FAISS and Streamlit")
    st.caption("ZARPOSH JEWELLERS © 2026")

# ---------------- Header ----------------
st.markdown(
    f'<div class="hero">{icon("gem", 34)}'
    '<div class="hero-title">How can I help you today?</div>'
    '<div class="hero-sub">Ask about orders, delivery, returns, warranty and more.</div></div>',
    unsafe_allow_html=True,
)


# ---------------- API key and knowledge base ----------------
def get_api_key():
    try:
        return str(st.secrets["GROQ_API_KEY"]).strip()
    except (KeyError, FileNotFoundError):
        return ""


api_key = get_api_key()
if not api_key:
    st.error(
        "Groq API key is missing. Add GROQ_API_KEY in Streamlit Secrets.",
        icon=":material/key:",
    )
    st.stop()

try:
    index, chunks = load_vector_database()
except FileNotFoundError as error:
    st.error(f"Missing application files: {error}", icon=":material/folder_off:")
    st.info("Keep index.faiss and chunks.json where rag.py expects them.", icon=":material/info:")
    st.stop()
except Exception as error:
    st.error(f"Could not load the knowledge base: {error}", icon=":material/error:")
    st.stop()

# ---------------- Chat ----------------
typed = st.chat_input("Ask about your brand policies...")
prompt = st.session_state.pop("pending_question", None) or typed

if not st.session_state.messages and not prompt:
    st.markdown("#### Suggested questions")
    columns = st.columns(2)
    for i, (question_icon, question) in enumerate(SUGGESTIONS):
        columns[i % 2].button(
            question,
            icon=question_icon,
            key=f"suggestion_{i}",
            width="stretch",
            on_click=queue_question,
            args=(question,),
        )

for number, message in enumerate(st.session_state.messages):
    show_message(number, message)

if prompt:
    user_message = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_message)
    show_message(len(st.session_state.messages) - 1, user_message)

    try:
        with st.spinner("Searching your policy documents..."):
             answer, sources = generate_answer(
        question,
        retrieved,
        api_key
    )
    return answer, sources
    except Exception as error:
        st.error(f"Something went wrong: {error}", icon=":material/error:")
        st.exception(error)  # temporary, for debugging
    else:
        reply = {"role": "assistant", "content": answer, "sources": sources}
        st.session_state.messages.append(reply)
        show_message(len(st.session_state.messages) - 1, reply)
