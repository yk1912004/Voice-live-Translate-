import os
import tkinter as tk
from tkinter import ttk
import speech_recognition as sr
from deep_translator import GoogleTranslator
from gtts import gTTS
import pygame
from langdetect import detect

# --- Simple Modern Theme Colors ---
BG_MAIN = "#f7f7f7"      # Light gray
BG_PANEL = "#ffffff"     # White
FG_TEXT = "#222831"      # Dark gray
FG_ACCENT = "#393e46"    # Accent dark
BTN_RUN = "#00adb5"      # Teal
BTN_KILL = "#ff5722"     # Orange
BTN_ABOUT = "#eeeeee"    # Light button

win = tk.Tk()
win.geometry("600x520")
win.title("Real-Time Voice Translator")
win.configure(bg=BG_MAIN)

header = tk.Label(
    win,
    text="Real-Time Voice Translator",
    font=("Segoe UI", 18, "bold"),
    bg=BG_MAIN,
    fg=FG_ACCENT,
    pady=10
)
header.pack()

input_label = tk.Label(win, text="Recognized Text", font=("Segoe UI", 11, "bold"), bg=BG_MAIN, fg=FG_ACCENT)
input_label.pack(pady=(10, 0))
input_text = tk.Text(win, height=4, width=55, bg=BG_PANEL, fg=FG_TEXT, font=("Segoe UI", 11), relief="flat", bd=1)
input_text.pack(pady=(0, 10))

output_label = tk.Label(win, text="Translated Text", font=("Segoe UI", 11, "bold"), bg=BG_MAIN, fg=FG_ACCENT)
output_label.pack()
output_text = tk.Text(win, height=4, width=55, bg=BG_PANEL, fg=FG_TEXT, font=("Segoe UI", 11), relief="flat", bd=1)
output_text.pack(pady=(0, 10))

language_codes = {
    "English": "en",
    "Hindi": "hi",
    "Bengali": "bn",
    "Spanish": "es",
    "Chinese": "zh-CN",
    "Russian": "ru",
    "Japanese": "ja",
    "Korean": "ko",
    "German": "de",
    "French": "fr",
    "Tamil": "ta",
    "Telugu": "te",
    "Kannada": "kn",
    "Gujarati": "gu",
    "Punjabi": "pa"
}
language_names = list(language_codes.keys())

panel = tk.Frame(win, bg=BG_MAIN)
panel.pack(pady=8)

input_lang_label = tk.Label(panel, text="Input Language", font=("Segoe UI", 10), bg=BG_MAIN, fg=FG_ACCENT)
input_lang_label.grid(row=0, column=0, padx=8)
input_lang = ttk.Combobox(panel, values=language_names, font=("Segoe UI", 10), width=12)
input_lang.set("English")
input_lang.grid(row=1, column=0, padx=8)

arrow_label = tk.Label(panel, text="→", font=("Segoe UI", 12), bg=BG_MAIN, fg=FG_ACCENT)
arrow_label.grid(row=1, column=1, padx=8)

output_lang_label = tk.Label(panel, text="Output Language", font=("Segoe UI", 10), bg=BG_MAIN, fg=FG_ACCENT)
output_lang_label.grid(row=0, column=2, padx=8)
output_lang = ttk.Combobox(panel, values=language_names, font=("Segoe UI", 10), width=12)
output_lang.set("English")
output_lang.grid(row=1, column=2, padx=8)

keep_running = False

def update_translation():
    global keep_running
    if keep_running:
        r = sr.Recognizer()
        with sr.Microphone() as source:
            input_text.insert(tk.END, "Listening...\n")
            win.update()
            audio = r.listen(source)
            try:
                speech_text = r.recognize_google(audio)
                input_text.insert(tk.END, f"{speech_text}\n")
                if speech_text.lower() in {'exit', 'stop'}:
                    keep_running = False
                    return
                try:
                    detected_lang = detect(speech_text)
                except Exception:
                    detected_lang = "en"
                detected_lang_name = next((name for name, code in language_codes.items() if code.startswith(detected_lang)), "English")
                input_lang.set(detected_lang_name)
                source_code = language_codes.get(input_lang.get(), "en")
                target_code = language_codes.get(output_lang.get(), "en")
                translated_text = GoogleTranslator(source=source_code, target=target_code).translate(text=speech_text)
                voice = gTTS(translated_text, lang=target_code)
                voice.save('voice.mp3')
                pygame.mixer.init()
                pygame.mixer.music.load('voice.mp3')
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    win.update()
                pygame.mixer.music.stop()
                pygame.mixer.quit()
                os.remove('voice.mp3')
                output_text.insert(tk.END, f"{translated_text}\n")
                input_text.insert(tk.END, f"Detected Language: {detected_lang_name}\n")
            except sr.UnknownValueError:
                output_text.insert(tk.END, "Could not understand.\n")
            except sr.RequestError:
                output_text.insert(tk.END, "Could not request from Google.\n")
    win.after(100, update_translation)

def run_translator():
    global keep_running
    if not keep_running:
        keep_running = True
        input_text.delete(1.0, tk.END)
        output_text.delete(1.0, tk.END)
        update_translation()

def kill_execution():
    global keep_running
    keep_running = False
    input_text.insert(tk.END, "Translation stopped.\n")

def open_about_page():
    about_window = tk.Toplevel()
    about_window.title("About")
    about_window.configure(bg=BG_PANEL)
    about_text = tk.Text(about_window, height=8, width=45, bg=BG_PANEL, fg=FG_TEXT, font=("Segoe UI", 11), relief="flat")
    about_text.insert("1.0", """
    Real-Time Voice Translator

    Speak in your language and get instant translation with voice output.

    Powered by Google Speech Recognition, Deep Translator, and gTTS.

    Say 'exit' or 'stop' to end translation.
    """)
    about_text.config(state="disabled")
    about_text.pack(padx=10, pady=10)
    close_button = tk.Button(about_window, text="Close", command=about_window.destroy, bg=BTN_ABOUT, fg=FG_ACCENT, font=("Segoe UI", 10, "bold"))
    close_button.pack(pady=5)

btn_panel = tk.Frame(win, bg=BG_MAIN)
btn_panel.pack(pady=18)

run_button = tk.Button(btn_panel, text="Start", command=run_translator, bg=BTN_RUN, fg=BG_PANEL, font=("Segoe UI", 11, "bold"), width=14, relief="flat")
run_button.grid(row=0, column=0, padx=10)

kill_button = tk.Button(btn_panel, text="Stop", command=kill_execution, bg=BTN_KILL, fg=BG_PANEL, font=("Segoe UI", 11, "bold"), width=14, relief="flat")
kill_button.grid(row=0, column=1, padx=10)

about_button = tk.Button(btn_panel, text="About", command=open_about_page, bg=BTN_ABOUT, fg=FG_ACCENT, font=("Segoe UI", 11, "bold"), width=14, relief="flat")
about_button.grid(row=0, column=2, padx=10)

footer = tk.Label(
    win,
    text="Made for seamless communication",
    font=("Segoe UI", 9, "italic"),
    bg=BG_MAIN,
    fg=FG_ACCENT
)
footer.pack(side="bottom", pady=6)

win.mainloop()
