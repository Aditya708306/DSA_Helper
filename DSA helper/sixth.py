import streamlit as st
import google.generativeai as genai
import speech_recognition as sr
import tempfile
import os
import json
genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

@st.cache_resource
def load_model():
    return genai.GenerativeModel("gemini-2.5-flash")

model = load_model()

st.title("Learn and Grow")

st.sidebar.image("logo.jpg", width=200)
st.sidebar.write("Home")
st.sidebar.markdown('<div class="sidebar-spacer"></div>', unsafe_allow_html=True)

# Bottom profile
st.sidebar.markdown(
    """
    <div class="sidebar-profile">
        <img src="https://cdn-icons-png.flaticon.com/512/3135/3135715.png" width="40"><br>
        <b>Aditya Patil</b><br>
        <small>AI Study Buddy</small>
    </div>
    <style>
        .sidebar-profile {
            margin-bottom:0;
            padding: 10px 0px;
            border-top: 1px solid #e0e0e0;
            text-align: center;
        }
    </style>
    """,
    unsafe_allow_html=True
)

FILE = "chat_history.json"
def load_history():
    try:
        if os.path.exists(FILE):
            with open(FILE, "r") as f:
                return json.load(f)
    except Exception:
        return {}
    return {}


# saving history
def save_history(messages):
    try:
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
    except Exception:
        # fail silently for now; could add st.error or logging
        pass


if "messages" not in st.session_state:
    data = load_history()

    # If file empty → create first chat
    if not data:
        data = {"Chat 1": []}

    st.session_state.messages = data

if st.sidebar.button("➕ New Chat"):
    new_chat = f"Chat {len(st.session_state.messages)+1}"
    st.session_state.messages[new_chat] = []
    save_history(st.session_state.messages)
    st.rerun()

chat_id = st.sidebar.selectbox(
    "Chats",
    list(st.session_state.messages.keys())
)
messages=st.session_state.messages[chat_id]

def audio_to_text(audio_bytes):
    r = sr.Recognizer() 
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        f.write(audio_bytes)
        audio_path = f.name

    with sr.AudioFile(audio_path) as source:
        audio = r.record(source)

    try:
        return r.recognize_google(audio)
    except:
        return None
    finally:
        os.remove(audio_path)

deep_think = st.checkbox("Deep think", value=False, help="Enable longer, deeper responses")
prompt = st.chat_input(
    "Ask something… (type or speak)",
    accept_audio=True,
)


if prompt:
    user_text = None
    if prompt.audio is not None:
        user_text = audio_to_text(prompt.audio.getvalue())
    else:
        user_text = prompt.text

    if user_text:
        # Save user message
        messages.append(
            {"role":"user","content":user_text}
        )

        # Gemini response (use cached model)
        try:
            if deep_think:
                response = model.generate_content(
                    f"Think deep about:\n{user_text} and explain in short"
                )
            else:
                response = model.generate_content(
                    f"Explain this:\n{user_text}"
                )
            assistant_text = response.text
        except Exception as e:
            assistant_text = "Sorry — I couldn't get a response from the model right now."
            # optional: log the exception to a file or st.error in UI

        messages.append(
            {"role":"assistant","content":assistant_text}
        )

        save_history(st.session_state.messages)


# Render chat history
for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
