import uuid
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.markdown("""<style>
/* Abstract background: layered color blobs + faint diagonal pattern */
.stApp {
    background:
        radial-gradient(circle at 15% 20%, rgba(37, 99, 235, 0.35) 0, transparent 40%),
        radial-gradient(circle at 85% 15%, rgba(236, 72, 153, 0.30) 0, transparent 38%),
        radial-gradient(circle at 70% 85%, rgba(16, 185, 129, 0.30) 0, transparent 42%),
        radial-gradient(circle at 10% 90%, rgba(245, 158, 11, 0.28) 0, transparent 35%),
        repeating-linear-gradient(45deg, rgba(0,0,0,0.03) 0, rgba(0,0,0,0.03) 2px, transparent 2px, transparent 18px),
        #f5f7fb;
    background-attachment: fixed;
}

/* Visible, light-weight text pinned to the TOP of the page */
.stApp::before {
    content: "ADAMA SCIENCE AND TECHNOLOGY UNIVERSITY";
    position: fixed;
    top: 14px;
    left: 0;
    right: 0;
    text-align: center;
    font-size: 0.95rem;
    font-weight: 300;
    letter-spacing: 0.35em;
    color: rgba(31, 41, 55, 0.75);
    z-index: 999;
    pointer-events: none;
}

/* Visible, light-weight text pinned to the BOTTOM of the page */
.stApp::after {
    content: "DON'T ASK WEIRDO QUESTIONS LOL, I BUILT THIS SHIT;ME! BRICK BY BRICK.(DIDN'T USED AI FOR THIS TEXT:)";
    position: fixed;
    bottom: 28px;
    left: 0;
    right: 0;
    text-align: center;
    font-size: 1rem;
    font-weight: 600;
    font-style: italic;
    letter-spacing: 0.2em;
    color: rgba(17, 24, 39, 0.95);
    z-index: 999;
    pointer-events: none;
}
/* Leave room so the content never touches the top/bottom text */
.block-container {
    background: rgba(255, 255, 255, 0.78);
    backdrop-filter: blur(6px);
    border-radius: 16px;
    padding: 2rem 2.5rem !important;
    margin-top: 3.5rem;
    margin-bottom: 3.5rem;
}

/* Hide Streamlit's top bar so it doesn't cover the top text */
header[data-testid="stHeader"] {
    background: transparent;
}

/* Text styling (lighter bold) */
h1 { font-weight: 500 !important; letter-spacing: -0.5px; }
h2, h3 { font-weight: 400 !important; }
strong, b { font-weight: 600 !important; }
p, li { font-size: 1.05rem; line-height: 1.7; }

.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 0.5rem 1.5rem;
}
</style>
""", unsafe_allow_html=True)

# ---------- session state (chat history + session id for the agent's memory) ----------
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.messages = []


def send(message):
    r = requests.post(
        f"{API_URL}/chat",
        json={"session_id": st.session_state.session_id, "message": message},
        timeout=180,
    )
    r.raise_for_status()
    return r.json()["reply"]


# ---------- sidebar ----------
with st.sidebar:
    st.header("Study Agent")
    st.write("Try:")
    st.markdown(
        "- Explain a topic from my notes\n"
        "- Make a 5-question quiz and save it\n"
        "- My exam is on 2026-12-30, make a study plan\n"
        "- Make the quiz harder"
    )
    if st.button("New chat"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

# ---------- main chat ----------
st.title("ASTU Study Companion Agent")

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

if prompt := st.chat_input("Ask a question, request a quiz, make a plan..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                reply = send(prompt)
            except Exception as e:
                reply = f"Error talking to the backend: {e}"
        st.write(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})