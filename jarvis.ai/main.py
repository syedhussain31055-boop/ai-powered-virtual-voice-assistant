import datetime
import os
import sys
import time
import urllib.parse
import webbrowser
import pyautogui
import pyttsx3
import speech_recognition as sr
import json
import pickle
import random
import numpy as np
import psutil
import requests
import pyjokes
import screen_brightness_control as sbc
import wikipedia
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

# Configuration
WEATHER_API_KEY = "weather api key"
NEWS_API_KEY = "news api key"

with open("intents.json", "r", encoding="utf-8") as file:
    data = json.load(file)

model = load_model("chat_model.h5", compile=False)
model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])

with open("tokenizer.pkl", "rb") as f:
    tokenizer = pickle.load(f)

with open("label_encoder.pkl", "rb") as encoder_file:
    label_encoder = pickle.load(encoder_file)

# Initialize TTS engine
def speak(text: str):
    print("Assistant:", text)
    engine = pyttsx3.init('sapi5')   # fresh engine every time
    voices = engine.getProperty("voices")
    engine.setProperty("voice", voices[0].id)
    engine.setProperty("rate", 170)
    engine.setProperty("volume", 1.0)
    engine.say(text)
    engine.runAndWait()
    engine.stop()



def speak(text: str):
    print("Assistant:", text)

    engine = pyttsx3.init('sapi5')
    voices = engine.getProperty("voices")

    if voices:
        engine.setProperty("voice", voices[0].id)

    engine.setProperty("rate", 170)
    engine.setProperty("volume", 1.0)

    engine.say(text)
    engine.runAndWait()
    engine.stop()



def open_youtube(command):
    speak("Opening YouTube...")
    cmd = command.lower()
    if "search" in cmd or "play" in cmd:
        query = (
            cmd.replace("search", "")
            .replace("play", "")
            .replace("on youtube", "")
            .replace("youtube", "")
            .strip()
        )
        if query != "":
            search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
            webbrowser.open(search_url)
            speak(f"Here are the YouTube results for {query}.")
        else:
            webbrowser.open("https://www.youtube.com")
    else:
        webbrowser.open("https://www.youtube.com")


def command() -> str:
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        r.pause_threshold = 1
        r.energy_threshold = 1000
        print("Listening...", end="", flush=True)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=7)
            print("\rRecognizing...", end="", flush=True)
            query = r.recognize_google(audio, language="en-in")
            print(f"\rUser said: {query}\n")
            return query.lower().strip()
        except Exception:
            return "none"


def cal_day():
    return datetime.datetime.today().strftime("%A")


def wishMe():
    hour = datetime.datetime.now().hour
    t = datetime.datetime.now().strftime("%I:%M%p")
    day = cal_day()

    if hour < 12:
        speak(f"Good morning, it's {day} and the time is {t}")
    elif hour < 17:
        speak(f"Good afternoon, it's {day} and the time is {t}")
    else:
        speak(f"Good evening, it's {day} and the time is {t}")


# Features
def play_media(query):
    if "song" in query or "music" in query:
        speak("Playing your favorite song")
        music_dir = "C:\\Users\\ELCOT\\Music"
        try:
            songs = os.listdir(music_dir)
            if songs:
                os.startfile(os.path.join(music_dir, songs[0]))
            else:
                speak("No songs found in Music folder")
        except:
            speak("Something went wrong with Music folder.")

    elif "video" in query or "movie" in query:
        speak("Playing a video")
        video_dir = "C:\\Users\\ELCOT\\Videos"
        try:
            videos = os.listdir(video_dir)
            if videos:
                os.startfile(os.path.join(video_dir, videos[0]))
            else:
                speak("No videos found in Videos folder")
        except:
            speak("Something went wrong with Videos folder.")

    elif "youtube" in query:
        if "open" in query:
            speak("Opening YouTube homepage")
            webbrowser.open("https://www.youtube.com/")
        else:
            speak("What should I search on YouTube?")
            search_term = command()
            if search_term != "none":
                url = f"https://www.youtube.com/results?search_query={search_term}"
                webbrowser.open(url)
                speak(f"Here are results for {search_term} on YouTube.")
            else:
                speak("I didn't get what to search.")


def social_media(query):
    links = {
        "facebook": "https://www.facebook.com/",
        "whatsapp": "https://web.whatsapp.com/",
        "discord": "https://discord.com/",
        "instagram": "https://www.instagram.com/",
    }
    for key, url in links.items():
        if key in query:
            speak(f"Opening {key}")
            webbrowser.open(url)
            return


def openApp(query):
    apps = {"calculator": "calc.exe", "notepad": "notepad.exe", "paint": "mspaint.exe"}
    for name, path in apps.items():
        if name in query:
            speak(f"Opening {name}")
            os.startfile(f"C:\\Windows\\System32\\{path}")


def closeApp(query):
    apps = {"calculator": "calc.exe", "notepad": "notepad.exe", "paint": "mspaint.exe"}
    for name, proc in apps.items():
        if name in query:
            speak(f"Closing {name}")
            os.system(f"taskkill /f /im {proc}")


def browsing(query):
    if "google" in query or "search" in query:
        speak("What should I search on Google?")
        s = command()
        if s != "none":
            webbrowser.open(f"https://www.google.com/search?q={s}")
            speak(f"Here are results for {s} on Google.")
        else:
            speak("I didn't get the search query.")


def condition():
    cpu = psutil.cpu_percent()
    battery = psutil.sensors_battery()
    speak(f"CPU usage is {cpu} percent")
    if battery:
        speak(f"Battery is at {battery.percent} percent")


def chatbot_reply(query):
    padded_seq = pad_sequences(
        tokenizer.texts_to_sequences([query]), maxlen=20, truncating="post"
    )
    result = model.predict(padded_seq, verbose=0)
    tag = label_encoder.inverse_transform([np.argmax(result)])[0]

    for intent in data["intents"]:
        if intent["tag"] == tag:
            response = random.choice(intent["responses"])
            speak(response)
            return


def get_weather():
    speak("Which city?")
    city = command()
    if city == "none":
        return

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    res = requests.get(url).json()

    if res.get("main"):
        temp = res["main"]["temp"]
        desc = res["weather"][0]["description"]
        speak(f"The temperature in {city} is {temp}°C with {desc}.")
    else:
        speak("City not found.")


def news():
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}"
    res = requests.get(url).json()
    for i, a in enumerate(res.get("articles", [])[:5], start=1):
        speak(f"News {i}: {a['title']}")


def tell_joke():
    joke = pyjokes.get_joke()
    speak(joke)


def take_screenshot():
    img = pyautogui.screenshot()
    file = f"screenshot_{int(time.time())}.png"
    img.save(file)
    speak(f"Screenshot saved as {file}")


def tell_time_date():
    now = datetime.datetime.now()
    speak(
        f"Today is {now.strftime('%A, %B %d, %Y')} and the time is {now.strftime('%I:%M %p')}"
    )


def volume_control(query):
    vol = engine.getProperty("volume")
    if "increase" in query or "up" in query:
        vol = min(vol + 0.1, 1.0)
        engine.setProperty("volume", vol)
        speak("Volume increased.")
    elif "decrease" in query or "down" in query:
        vol = max(vol - 0.1, 0.0)
        engine.setProperty("volume", vol)
        speak("Volume decreased.")
    elif "mute" in query:
        engine.setProperty("volume", 0.0)
        speak("Volume muted.")
    elif "max" in query:
        engine.setProperty("volume", 1.0)
        speak("Volume set to maximum.")


# Main Loop
if __name__ == "__main__":
    wishMe()
    while True:
        query = command()

        if query == "none":
            continue

        if any(word in query for word in ["youtube", "song", "music", "video"]):
            play_media(query)

        elif any(word in query for word in ["facebook", "whatsapp", "discord", "instagram"]):
            social_media(query)

        elif "open" in query and any(x in query for x in ["calculator", "notepad", "paint"]):
            openApp(query)

        elif "close" in query and any(x in query for x in ["calculator", "notepad", "paint"]):
            closeApp(query)

        elif "google" in query or "search" in query:
            browsing(query)

        elif "condition" in query or "system" in query:
            condition()

        elif "weather" in query:
            get_weather()

        elif "news" in query:
            news()

        elif "joke" in query:
            tell_joke()

        elif "screenshot" in query:
            take_screenshot()

        elif "time" in query or "date" in query:
            tell_time_date()

        elif "volume" in query:
            volume_control(query)

        elif "your name" in query or "who are you" in query:
            speak("I am your AF voice assistant.")

        elif "exit" in query or "quit" in query:
            speak("Goodbye, shutting down.")
            sys.exit()

        else:
            chatbot_reply(query)
