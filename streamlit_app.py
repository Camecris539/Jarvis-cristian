import streamlit as st
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
from gtts import gTTS
from openai import OpenAI
import tempfile, os

st.set_page_config(page_title="Jarvis", layout="centered")
st.title("🤖 Jarvis - Assistente Vocale")
st.caption("Premi e parla")

client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

audio = mic_recorder(start_prompt="🎤 Parla", stop_prompt="Stop", key="rec")

if audio and audio['bytes']:
    st.audio(audio['bytes'])
    with st.spinner("Ti sto ascoltando..."):
        recognizer = sr.Recognizer()
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(audio['bytes'])
            tmp_path = tmp.name
        with sr.AudioFile(tmp_path) as source:
            text = recognizer.recognize_google(recognizer.record(source), language="it-IT")
        st.write("**Tu:**", text)
        os.remove(tmp_path)

    with st.spinner("Jarvis sta pensando..."):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role":"user","content": text}]
        )
    reply = response.choices[0].message.content
    st.write("**Jarvis:**", reply)

    tts = gTTS(reply, lang="it")
    tts.save("reply.mp3")
    st.audio("reply.mp3", autoplay=True)
