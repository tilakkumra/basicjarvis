import customtkinter as ctk
import pyttsx3
import speech_recognition as sr
import datetime
import os
import wikipedia
import pyautogui
import webbrowser
import openai
import requests
import json
import threading

# ---------------- TTS Engine ----------------
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

def speak(audio):
    output_textbox.insert("end", f"Jarvis: {audio}\n")
    output_textbox.see("end")
    engine.say(audio)
    engine.runAndWait()

# ---------------- Greeting ----------------
def wishings():
    hour = int(datetime.datetime.now().hour)
    if hour < 12:
        speak("Good morning, boss")
    elif hour < 17:
        speak("Good afternoon, boss")
    elif hour < 21:
        speak("Good evening, boss")
    else:
        speak("Good night, boss")

# ---------------- News API ----------------
def get_news():
    api_key = "cbdf7c1891f54e4a8bef2c617dd88963"
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={api_key}"
    response = requests.get(url)
    data = response.json()

    if data["status"] == "ok":
        articles = data["articles"][:5]
        for i, article in enumerate(articles, 1):
            headline = article["title"]
            speak(f"News {i}: {headline}")
    else:
        speak("Sorry sir, I could not fetch the news right now.")

# ---------------- Speech Recognition ----------------
def commands():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        speak("Listening...")
        r.pause_threshold = 1
        audio = r.listen(source)

    try:
        query = r.recognize_google(audio, language='en-in')
        output_textbox.insert("end", f"You: {query}\n")
        output_textbox.see("end")
    except:
        speak("Please tell me again")
        query = "none"
    return query.lower()

# ---------------- Chat with GPT ----------------
openai.api_key = "YOUR_OPENAI_API_KEY"

def chat_with_gpt(prompt):
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "You are Jarvis, an AI assistant."},
            {"role": "user", "content": prompt}
        ]
    )
    answer = response['choices'][0]['message']['content'].strip()
    return answer

# ---------------- Handle Commands ----------------
def handle_query(query):
    query = query.lower()
    output_textbox.insert("end", f"You: {query}\n")
    output_textbox.see("end")

    if "wikipedia" in query:
        speak("Searching in Wikipedia")
        try:
            results = wikipedia.summary(query.replace("wikipedia", ""), sentences=2)
            speak(results)
        except:
            speak("No results found, sir.")

    elif "open youtube" in query:
        webbrowser.open("https://youtube.com")
        speak("Opening YouTube, sir")

    elif "hi, hello," in query:
        speak("hello sir how can i help u")

    elif "open google" in query:
        os.startfile("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")
        speak("Opening Google Chrome, sir")

    elif "time" in query:
        strTime = datetime.datetime.now().strftime("%H:%M:%S")
        speak(f"Sir, the time is {strTime}")

    elif "open notepad" in query:
        os.startfile("C:\\Windows\\System32\\notepad.exe")
        speak("Opening Notepad, sir")

    elif "news" in query:
        speak("Fetching latest news...")
        get_news()

    elif "ask gpt" in query:
        speak("What would you like to ask GPT?")
        prompt = commands()
        response = chat_with_gpt(prompt)
        speak(response)

    elif "exit program" in query or "quit" in query:
        speak("Goodbye, boss")
        app.quit()

    else:
        speak("Sorry, I don't understand that command.")

# ---------------- GUI ----------------
def start_voice_mode():
    wishings()
    speak("Yes boss, what can I do for you?")
    while True:
        query = commands()
        if query != "none":
            handle_query(query)

def run_voice_in_background():
    threading.Thread(target=start_voice_mode, daemon=True).start()

def run_text_command():
    
    query = input_entry.get()
    input_entry.delete(0, "end")
    if query.strip():
        handle_query(query)

# Main GUI
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Jarvis AI Assistant")
app.geometry("700x550")

title_label = ctk.CTkLabel(app, text="Jarvis AI Assistant", font=("Arial", 24, "bold"))
title_label.pack(pady=10)

output_textbox = ctk.CTkTextbox(app, width=650, height=300, font=("Arial", 14))
output_textbox.pack(pady=10)

# Input box for typing commands
input_frame = ctk.CTkFrame(app)
input_frame.pack(pady=10)

input_entry = ctk.CTkEntry(input_frame, width=450, placeholder_text="Type your command here...")
input_entry.grid(row=0, column=0, padx=10)

send_button = ctk.CTkButton(input_frame, text="Send", command=run_text_command)
send_button.grid(row=0, column=1)

# Buttons for quick actions
btn_frame = ctk.CTkFrame(app)
btn_frame.pack(pady=10)

ctk.CTkButton(btn_frame, text="🎤 Start Voice Mode", command=run_voice_in_background).grid(row=0, column=0, padx=10)
ctk.CTkButton(btn_frame, text="📰 News", command=get_news).grid(row=0, column=1, padx=10)
ctk.CTkButton(btn_frame, text="🕒 Time", command=lambda: handle_query("time")).grid(row=0, column=2, padx=10)
ctk.CTkButton(btn_frame, text="❌ Exit", command=app.quit).grid(row=0, column=3, padx=10)

app.mainloop()
