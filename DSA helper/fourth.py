import streamlit as st
import google.generativeai as genai
import speech_recognition as sr
import tempfile
import os

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

st.title("Learn and Grow 🌱")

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

        # Gemini response
        model = genai.GenerativeModel("gemini-2.5-flash")
        if deep_think:
            response = model.generate_content(
                f"Think deep about:\n{user_text} and explain in short"
            )
        else:
            response = model.generate_content(
                f"Explain this:\n{user_text}"
            )

        st.session_state.messages.append(
            {"role": "assistant", "content": response.text}
        )

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
