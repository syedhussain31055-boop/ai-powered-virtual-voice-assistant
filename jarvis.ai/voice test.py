import pyttsx3

engine = pyttsx3.init()

voices = engine.getProperty('voices')

print("Voices Available:")
for i, voice in enumerate(voices):
    print(i, voice.id)

engine.setProperty('voice', voices[0].id)
engine.setProperty('rate', 170)
engine.setProperty('volume', 1.0)

engine.say("Hello Hussain, this is a voice test")
engine.runAndWait()
