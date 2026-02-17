import pyttsx3

engine = pyttsx3.init('sapi5')
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)

engine.say("Hello Hussain, your voice assistant is working")
engine.runAndWait()
