import json
import pickle
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

model = load_model("chat_model.h5")
tokenizer = pickle.load(open("tokenizer.pkl", "rb"))
label_encoder = pickle.load(open("label_encoder.pkl", "rb"))

with open("intents.json") as file:
    data = json.load(file)

def predict_class(text):
    sequence = tokenizer.texts_to_sequences([text])
    padded = pad_sequences(sequence, maxlen=20)
    result = model.predict(padded)
    tag = label_encoder.inverse_transform([np.argmax(result)])[0]
    return tag

while True:
    text = input("You: ")
    tag = predict_class(text)

    for intent in data["intents"]:
        if intent["tag"] == tag:
            print("Bot:", np.random.choice(intent["responses"]))
