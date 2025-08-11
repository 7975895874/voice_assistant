import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import os
import sys
import subprocess
import random
import time

engine = pyttsx3.init()
engine.setProperty('rate', 170)  # speech rate
voices = engine.getProperty('voices')
if voices:
    engine.setProperty('voice', voices[0].id)  # change index if you want different voice

def speak(text):
    """Speak the given text out loud."""
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

recognizer = sr.Recognizer()
mic = None
try:
    mic = sr.Microphone()
except OSError:
    # If microphone not available, we'll still allow typed input fallback
    mic = None
    print("Microphone not found — assistant will use typed input fallback.")

def take_command(timeout=5, phrase_time_limit=7):
    """
    Listen from microphone and return recognized text.
    If mic isn't available or recognition fails, returns None.
    """
    if mic is None:
        return None

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.6)
        print("Listening...")
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            print("Listening timed out.")
            return None

    try:
        query = recognizer.recognize_google(audio, language='en-IN')  # change language if needed
        print("You said:", query)
        return query.lower()
    except sr.UnknownValueError:
        print("Sorry, I did not catch that.")
        return None
    except sr.RequestError:
        print("Speech recognition service is unavailable.")
        return None

def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}")

def search_wikipedia(query):
    try:
        speak("Searching Wikipedia...")
        # remove the word 'wikipedia' if present
        q = query.replace("wikipedia", "").replace("search", "").strip()
        result = wikipedia.summary(q, sentences=2, auto_suggest=True, redirect=True)
        speak(result)
    except Exception as e:
        print("Wiki error:", e)
        speak("Sorry, I couldn't find that on Wikipedia.")

def open_website(site_name):
    # basic mapping — you can extend
    mapping = {
        "youtube": "https://www.youtube.com",
        "google": "https://www.google.com",
        "github": "https://github.com",
        "gmail": "https://mail.google.com"
    }
    url = mapping.get(site_name, None)
    if url is None:
        # try to treat as raw URL or search
        if "." in site_name:
            url = "https://" + site_name
        else:
            url = f"https://www.google.com/search?q={site_name}"
    webbrowser.open(url)
    speak(f"Opening {site_name}")

def play_random_music(folder_path):
    if not os.path.isdir(folder_path):
        speak("Music folder not found.")
        return
    files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.mp3', '.wav', '.ogg'))]
    if not files:
        speak("No music files found in the folder.")
        return
    song = random.choice(files)
    path = os.path.join(folder_path, song)
    speak(f"Playing {song}")
    if sys.platform.startswith("win"):
        os.startfile(path)
    elif sys.platform.startswith("darwin"):
        subprocess.call(["open", path])
    else:
        subprocess.call(["xdg-open", path])

def open_app(app_name):
    # naive examples — customize per your OS and apps
    if sys.platform.startswith("win"):
        apps = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
        }
        exe = apps.get(app_name)
        if exe:
            subprocess.Popen(exe)
            speak(f"Opening {app_name}")
        else:
            speak(f"I don't have a mapping for {app_name} on Windows.")
    elif sys.platform.startswith("darwin"):
        # macOS example: use 'open -a "AppName"'
        subprocess.call(["open", "-a", app_name])
        speak(f"Opening {app_name}")
    else:
        speak("Open app feature not implemented for your OS in this sample.")

def fallback_input(prompt="Type your command: "):
    return input(prompt).lower()

# --- Main assistant loop ---
WAKE_WORDS = ("hey assistant", "ok assistant", "assistant", "hey jarvis", "jarvis")  # add preferred wake words

def is_wake_word(text):
    if not text:
        return False
    return any(text.startswith(w) or w in text for w in WAKE_WORDS)

def main_loop():
    speak("Hello! I am your assistant. Say 'assistant' to wake me up, or type 'exit' to quit.")
    while True:
        # Listen for wake word
        print("Waiting for wake word...")
        text = take_command(timeout=6, phrase_time_limit=5)
        if text is None:
            # fallback: let user type
            user_in = fallback_input("You (type) or say wakeword: ")
            if user_in.strip() == "" :
                continue
            text = user_in.lower()

        if text in ("exit", "quit", "shutdown"):
            speak("Goodbye!")
            break

        if is_wake_word(text):
            # get the actual command
            speak("Yes? How can I help you?")
            cmd = take_command(timeout=6, phrase_time_limit=10)
            if cmd is None:
                cmd = fallback_input("Please type your command: ")

            # --- command handling ---
            if "time" in cmd:
                tell_time()

            elif "wikipedia" in cmd or ("who is" in cmd) or ("what is" in cmd and "wikipedia" in text):
                # combine wake phrase text and cmd to create search query
                query = cmd
                search_wikipedia(query)

            elif "open" in cmd and any(site in cmd for site in ("youtube", "google", "github", "gmail")):
                for site in ("youtube", "google", "github", "gmail"):
                    if site in cmd:
                        open_website(site)
                        break

            elif cmd.startswith("open "):
                # open arbitrary website or app
                target = cmd.replace("open ", "").strip()
                # try website first
                if "http" in target or "." in target or target in ("youtube", "google", "github", "gmail"):
                    open_website(target)
                else:
                    open_app(target)

            elif "play music" in cmd or "play song" in cmd:
                # Change this folder to your music folder
                music_folder = os.path.expanduser("~/Music")
                play_random_music(music_folder)

            elif "search" in cmd:
                query = cmd.replace("search", "").strip()
                webbrowser.open(f"https://www.google.com/search?q={query}")
                speak(f"Searching Google for {query}")

            elif "terminate" in cmd or "stop" in cmd:
                speak("Terminating. Bye.")
                break

            else:
                speak("Sorry, I don't know that command yet. You can ask for the time, search Wikipedia, open websites, or play music.")

        else:
            # If wake word not detected, allow quick direct commands (optional)
            # For safety/verbosity, we ignore non-wake short commands unless typed.
            continue

if __name__ == "__main__":
    try:
        main_loop()
    except KeyboardInterrupt:
        speak("Interrupted. Goodbye.")