import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator
from gtts import gTTS
from gtts.lang import tts_langs
from langdetect import detect_langs
from io import BytesIO

# Page setup
st.set_page_config(page_title="Real-Time Voice Translator", page_icon="🌐", layout="centered")
st.title("🌐 Real-Time Voice Translator")
st.write("Speak in your language and get instant translation with voice output.")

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

# Start listening
if st.button("Start Listening"):
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎙️ Listening... Please speak now.")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            speech_text = recognizer.recognize_google(audio)
            st.write(f"**Recognized Text:** {speech_text}")

            # Detect language
            if input_lang == "Automatic Detection":
                try:
                    detected = detect_langs(speech_text)
                    detected_lang_code = detected[0].lang
                    detected_lang_name = next((name for name, code in language_codes.items() if code.startswith(detected_lang_code)), "English")
                    st.write(f"**Detected Language:** {detected_lang_name}")
                    source_code = language_codes.get(detected_lang_name, "en")
                except Exception:
                    source_code = "en"
                    st.warning("Could not confidently detect language. Defaulting to English.")
            else:
                source_code = language_codes.get(input_lang, "en")

            target_code = language_codes.get(output_lang, "en")

            # Translate and speak
            with st.spinner("Translating and generating audio..."):
                translated_text = GoogleTranslator(source=source_code, target=target_code).translate(text=speech_text)
                st.write(f"**Translated Text:** {translated_text}")

                # gTTS fallback
                supported_langs = tts_langs()
                tts_lang = target_code if target_code in supported_langs else "en"
                tts = gTTS(translated_text, lang=tts_lang)
                audio_bytes = BytesIO()
                tts.write_to_fp(audio_bytes)
                audio_bytes.seek(0)
                st.audio(audio_bytes, format="audio/mp3")

        except sr.UnknownValueError:
            st.error("❌ Could not understand audio.")
        except sr.RequestError:
            st.error("❌ Could not request results from Google Speech Recognition.")
        except Exception as e:
            st.error(f"⚠️ Unexpected error: {e}")

# Footer
st.markdown("---")
st.write("Powered by Google Speech Recognition, Deep Translator, and gTTS.")
st.write("[Visit Google](https://www.google.com/)")