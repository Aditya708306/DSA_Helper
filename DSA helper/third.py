import streamlit as st
import google.generativeai as genai
import speech_recognition as sr
import tempfile
import os

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

st.title("Learn and Grow 🌱")
prompt=st.chat_input(
    "Ask something..(type or speak)",
    accept_audio=True,
)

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

if prompt:
    user_text=None
    if prompt.audio is not None:
        user_text=audio_to_text(prompt.audio.getvalue())
        if user_text:
            st.subheader("🗣 You said:")
            st.write(user_text)
        else:
            st.error("Could not understand audio")
    elif prompt.text:
        user_text=prompt.text
        st.subheader("⌨️ You typed:")
        st.write(user_text)
    
    if user_text:
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(
            f"Explain this :\n{user_text}"
        )
        st.subheader("🤖 Gemini says:")
        st.write(response.text)
