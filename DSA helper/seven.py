import streamlit as st
import google.generativeai as genai
import speech_recognition as sr
import tempfile
import os

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

st.title("DSA Learning Helper..")

# sidebar
st.sidebar.image("DSA logo.png", width=200)
st.sidebar.write("Home")
st.sidebar.markdown('<div class="sidebar-spacer"></div>', unsafe_allow_html=True)

# Bottom profile
st.sidebar.markdown(
    """
    <div class="sidebar-profile">
        <img src="https://cdn-icons-png.flaticon.com/512/3135/3135715.png" width="40"><br>
        <b>Aditya Patil</b><br>
        <small>Learner</small>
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

if "messages" not in st.session_state:
    st.session_state.messages = []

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

deep_think=st.toggle("Deep think", False)
prompt = st.chat_input(
    "Ask something… (type or speak)",
    accept_audio=True,

)

# classification
def classify_query(text):
    text = text.lower()

    if any(w in text for w in ["error", "wrong", "not working", "bug"]):
        return "debug"
    elif "complexity" in text:
        return "complexity"
    elif "dry run" in text or "trace" in text:
        return "dry_run"
    else:
        return "concept"


def detect_topic(text):
    topics = {
        "array": ["array", "subarray"],
        "string": ["string", "substring"],
        "tree": ["tree", "bst", "binary tree"],
        "graph": ["graph", "bfs", "dfs"],
        "dp": ["dp", "dynamic programming"],
        "recursion": ["recursion", "recursive"]
    }

    for topic, words in topics.items():
        for w in words:
            if w in text.lower():
                return topic
    return "general"

if prompt:
    user_text = None
    if prompt.audio is not None:
        user_text = audio_to_text(prompt.audio.getvalue())
    else:
        user_text = prompt.text

    if user_text:
        # Save user message
        st.session_state.messages.append(
            {"role": "user", "content": user_text}
        )

        # RESPONSE ENGINE 
        query_type = classify_query(user_text)
        topic = detect_topic(user_text)

        if "weak_topics" not in st.session_state:
            st.session_state.weak_topics = {}

        st.session_state.weak_topics[topic] = st.session_state.weak_topics.get(topic, 0) + 1

        model = genai.GenerativeModel("gemini-2.5-flash")

        if query_type == "debug":
            prompt_text = f"""
            You are a DSA mentor.
            Do NOT give full solution.
            Only give hint and identify mistake.

            Student problem:
            {user_text}
            """

        elif query_type == "complexity":
            prompt_text = f"""
            Explain time and space complexity step-by-step:
            {user_text}
            """

        elif query_type == "dry_run":
            prompt_text = f"""
            Perform a dry run using a table format and explain each step:
            {user_text}
            """

        else:
            prompt_text = f"""
            Explain the concept in simple intuition and example:
            {user_text}
            """

        response = model.generate_content(prompt_text)

        weak = max(st.session_state.weak_topics, key=st.session_state.weak_topics.get)

        final_answer = response.text + f"\n\n📊 Weak Topic Detected: **{weak.upper()}** — practice more problems from this area."

        st.session_state.messages.append(
            {"role": "assistant", "content": final_answer}
        )


# chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

