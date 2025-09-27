import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator
from gtts import gTTS
from gtts.lang import tts_langs
from langdetect import detect_langs
from io import BytesIO
import os
import webbrowser
import subprocess
import speech_recognition as sr

# Path to your app
APP_PATH = r"C:\Users\Yuva\Desktop\Python\real-time-voice-translator-main\app.py"

# Open browser automatically
webbrowser.open("http://localhost:8501")

# Run streamlit
subprocess.run(["streamlit", "run", APP_PATH])


# Page setup
st.set_page_config(page_title="Real-Time Voice Translator", page_icon="🌐", layout="centered")
st.title("🌐 Real-Time Voice Translator")
st.write("Speak in your language or upload an audio file and get instant translation with voice output.")

# Language options
language_codes = {
    "English": "en", "Hindi": "hi", "Bengali": "bn", "Spanish": "es", "Chinese": "zh-CN",
    "Russian": "ru", "Japanese": "ja", "Korean": "ko", "German": "de", "French": "fr",
    "Tamil": "ta", "Telugu": "te", "Kannada": "kn", "Gujarati": "gu", "Punjabi": "pa"
}
language_names = list(language_codes.keys())

# UI controls
input_lang = st.selectbox("Input Language", ["Automatic Detection"] + language_names)
output_lang = st.selectbox("Output Language", language_names, index=0)

recognizer = sr.Recognizer()

# Upload audio option
audio_file = st.file_uploader("Or upload an audio file (mp3/wav)")

# Timeout slider
timeout_val = st.slider("Set listening timeout (sec)", 3, 10, 5)

if st.button("Start Listening") or audio_file:
    try:
        if audio_file:
            with sr.AudioFile(audio_file) as source:
                audio = recognizer.record(source)
        else:
            with sr.Microphone() as source:
                st.info("🎙️ Listening... Please speak now.")
                audio = recognizer.listen(source, timeout=timeout_val, phrase_time_limit=10)

        # Recognize speech
        speech_text = recognizer.recognize_google(audio)
        st.write(f"**Recognized Text:** {speech_text}")

        # Detect language if auto
        if input_lang == "Automatic Detection":
            detected = detect_langs(speech_text)
            detected_lang_code = detected[0].lang
            # Normalize Chinese
            if detected_lang_code == "zh":
                detected_lang_code = "zh-CN"
            detected_lang_name = next(
                (name for name, code in language_codes.items() if code.startswith(detected_lang_code)),
                "English"
            )
            st.write(f"**Detected Language:** {detected_lang_name}")
            st.write("Detection Confidence:", detected)
            source_code = language_codes.get(detected_lang_name, "en")
        else:
            source_code = language_codes.get(input_lang, "en")

        # Target language
        target_code = language_codes.get(output_lang, "en")

        # Translate
        with st.spinner("Translating and generating audio..."):
            translated_text = GoogleTranslator(source=source_code, target=target_code).translate(text=speech_text)
            st.write(f"**Translated Text:** {translated_text}")

            # gTTS handling
            supported_langs = tts_langs()
            lang_map = {"zh-CN": "zh-CN", "zh": "zh-CN"}  # expand if needed
            tts_lang = lang_map.get(target_code, target_code if target_code in supported_langs else "en")

            tts = gTTS(translated_text, lang=tts_lang)
            audio_bytes = BytesIO()
            tts.write_to_fp(audio_bytes)
            audio_bytes.seek(0)

            # Play and download
            st.audio(audio_bytes, format="audio/mp3")
            st.download_button("Download Audio", audio_bytes, file_name="translation.mp3", mime="audio/mp3")

    except sr.UnknownValueError:
        st.error("❌ Could not understand audio.")
    except sr.RequestError:
        st.error("❌ Could not request results from Google Speech Recognition.")
    except Exception as e:
        st.error(f"⚠️ Unexpected error: {e}")

# Footer
st.markdown("---")
st.write("Powered by Google Speech Recognition, Deep Translator, and gTTS.")

