import streamlit as st
import google.generativeai as genai
import speech_recognition as sr
import tempfile

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

st.title("Learn and Grow 🌱")
audio_file = st.audio_input("Ask something..")  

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
    

if audio_file:
    st.audio(audio_file)
    prompt=audio_to_text(audio_file.getvalue())

    if prompt :
        st.subheader("🗣 You said:")
        st.write(prompt)
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(
            f"Explain this in very simple words:\n{prompt}"
        )
        st.subheader("🤖 Gemini says:")
        st.write(response.text)

    else:
        st.error("Could not understand audio")
