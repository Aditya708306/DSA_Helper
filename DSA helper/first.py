import streamlit as st
import google.generativeai as genai

genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

st.title("Learn and Grow 🌱")

prompt = st.chat_input("Ask something")

if prompt:
    st.header(prompt)
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(
        f"Explain this in very simple words:\n{prompt}"
    )
    st.write(response.text)
