import speech_recognition as sr
import webbrowser
import musicLibrary
import requests
from openai import OpenAI
from gtts import gTTS
import pygame
import os
from dotenv import load_dotenv

load_dotenv()

print("OpenAI key loaded:", bool(os.getenv("OPENAI_API_KEY")))
print("NewsAPI key loaded:", bool(os.getenv("NEWS_API_KEY")))


# Initialize
recognizer = sr.Recognizer()

# Text to Speech (Google TTS)
def speak(text):
    tts = gTTS(text)
    tts.save('temp.mp3')

    pygame.mixer.init()
    pygame.mixer.music.load('temp.mp3')
    pygame.mixer.music.play()

    # Wait until speech finishes
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)

    pygame.mixer.music.unload()
    pygame.mixer.quit()

    os.remove("temp.mp3")


#AI Processing
def aiProcess(command):
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY")
    )

    completion = client.chat.completions.create(
        model="gpt-6-luna",
        messages=[
            {
                "role": "system",
                "content": "You are a virtual assistant named Jarvis skilled in general tasks like Alexa and Google Assistant. Give short responses please."
            },
            {
                "role": "user",
                "content": command
            }
        ]
    )

    return completion.choices[0].message.content


# Process Commands
def processCommand(c):

    if "open google" in c.lower():
        webbrowser.open("https://google.com")

    elif "open facebook" in c.lower():
        webbrowser.open("https://facebook.com")

    elif "open youtube" in c.lower():
        webbrowser.open("https://youtube.com")

    elif "open linkedin" in c.lower():
        webbrowser.open("https://linkedin.com")

    elif c.lower().startswith("play"):
        song = c.lower().split(" ")[1]
        link = musicLibrary.music[song]
        webbrowser.open(link)

    elif "headline" in c.lower():
        r = requests.get(
    f"https://newsapi.org/v2/top-headlines?country=in&apiKey={os.getenv('NEWS_API_KEY')}"
)

        if r.status_code == 200:
            data = r.json()
            articles = data.get('articles', [])

            for article in articles:
                speak(article['title'])

        else:
            speak("Sorry, unable to fetch news.")        

    else:
        output = aiProcess(c)
        speak(output)


# Main Program
if __name__ == "__main__":

    speak("Initializing Jervis....")

    while True:

        print("Recognizing...")

        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = recognizer.listen(source, timeout=2, phrase_time_limit=3)

            word = recognizer.recognize_google(audio)

            if word.lower() == "jervis":

                speak("Yes")

                with sr.Microphone() as source:
                    print("Jervis Active...")
                    audio = recognizer.listen(source)

                    command = recognizer.recognize_google(audio)
                    
                    processCommand(command)

        except Exception as e:
            print(f"Error: {e}")
