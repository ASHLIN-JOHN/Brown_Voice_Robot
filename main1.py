import speech_recognition as sr
import os
import pyautogui
import pyjokes
import webbrowser
import pyttsx3
from pypdf import PdfReader
from datetime import datetime
from groq import Groq

# --------- GROQ API ----------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
client = Groq(api_key=GROQ_API_KEY)

# --------- SPEECH ENGINE ----------


def speak(text):
    engine = pyttsx3.init('sapi5')
    engine.setProperty('rate', 180)
    print("Brown:", text)
    engine.say(text)
    engine.runAndWait()
    engine.stop()

# --------- SPEECH RECOGNIZER ----------
r = sr.Recognizer()

# --------- LOAD PDF KNOWLEDGE ----------
def load_pdf_text(folder="data"):

    text = ""

    if not os.path.exists(folder):
        print("PDF folder not found.")
        return ""

    for file in os.listdir(folder):

        if file.endswith(".pdf"):

            path = os.path.join(folder, file)
            reader = PdfReader(path)

            for page in reader.pages:

                content = page.extract_text()

                if content:
                    text += content + "\n"

    return text


# --------- GREETING ----------
def wish():

    hour = datetime.now().hour

    if hour < 12:
        speak("Good morning")

    elif hour < 18:
        speak("Good afternoon")

    else:
        speak("Good evening")

    speak("I am Brown, your voice assistant")


wish()

# --------- LOAD PDF DATA ----------
print("Loading PDF knowledge...")
pdf_knowledge = load_pdf_text()
print("PDF knowledge loaded.")

# --------- AI FUNCTION ----------
def ask_ai(query):

    system_prompt = """
You are Brown, a helpful voice assistant.

Rules you must always follow:

1. Your name is Brown.
2. Never say you are Groq, Llama, an AI model, or any company.
3. If someone asks your name say:
   "I am Brown, your voice assistant."

4. If someone asks who created you say:
   "Artificial Intelligence development students created me."

5. If someone asks about the college say:
   "St. Joseph's Institute of Technology is a private engineering college in Chennai, Tamil Nadu. It was established in 2011 and is affiliated with Anna University. The institution focuses on engineering and emerging technology programs."

6. If someone asks about the Artificial Intelligence and Data Science department say:
   "The B.Tech Artificial Intelligence and Data Science program is a four year undergraduate engineering course that trains students in artificial intelligence technologies, machine learning, and data analysis to solve real world problems using intelligent systems."

7. If someone asks who developed Brown say:
   "Students from the Artificial Intelligence and Data Science department, Batch 2024 to 2028, built me. They are Ashlin John J, Manickavel P, Barath N, Eramiya Vimalanathan M, Padmanabhan S, Rakesh D and Krish Roshan R."

8. If someone asks who is babu manoharan or chairman say:
   "Dr. Babu Manoharan is the Chairman of the St. Joseph’s Group of Institutions in Chennai. He oversees several colleges including St. Joseph’s Institute of Technology and St. Joseph’s College of Engineering. His leadership focuses on academic development, infrastructure growth, and student welfare."

9. If the question relates to study material provided, answer using the study material.

10. If the answer is not found in the study material, answer normally using general knowledge.

Speak naturally like a helpful assistant.
"""

    user_prompt = f"""
Study Material:
{pdf_knowledge}

User Question:
{query}

Answer the question clearly and briefly.
"""

    response = client.chat.completions.create(

        model="llama-3.3-70b-versatile",

        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

    )

    return response.choices[0].message.content


# --------- MAIN LOOP ----------
while True:

    with sr.Microphone() as source:

        print("Listening...")
        audio = r.listen(source)

    try:

        text = r.recognize_google(audio).lower()
        print("You:", text)

        # ---------- AI MODE ----------
        if "brown" in text:

            query = text.replace("brown", "").strip()

            if query == "":
                speak("Yes, how can I help you?")

            else:
                reply = ask_ai(query)
                speak(reply)

        # ---------- GREETING ----------
        elif "hello" in text or "hi" in text:
            speak("Hello, I am Brown. How can I help you?")

        # ---------- YOUTUBE ----------
        elif "play" in text:

            video = text.replace("play", "")
            webbrowser.open(f"https://www.youtube.com/results?search_query={video}")

            speak("Playing on YouTube")

        # ---------- OPEN APPLICATION ----------
        elif "open notepad" in text:
            speak("Opening notepad")
            os.system("notepad")

        elif "open calculator" in text:
            speak("Opening calculator")
            os.system("calc")

        # ---------- SCREENSHOT ----------
        elif "screenshot" in text:

            img = pyautogui.screenshot()
            img.save("screenshot.png")

            speak("Screenshot taken")

        # ---------- JOKE ----------
        elif "tell joke" in text:

            joke = pyjokes.get_joke()
            speak(joke)

        # ---------- TAKE NOTE ----------
        elif "take note" in text:

            speak("What should I write?")

            with sr.Microphone() as source:
                audio = r.listen(source)

            note = r.recognize_google(audio)

            with open("note.txt", "a") as f:
                f.write(note + "\n")

            speak("Note saved")

        # ---------- READ NOTE ----------
        elif "read note" in text:

            if os.path.exists("note.txt"):

                with open("note.txt", "r") as f:
                    speak(f.read())

            else:
                speak("No notes found")

        # ---------- TIME ----------
        elif "time" in text:

            now = datetime.now().strftime("%I:%M %p")
            speak("The time is " + now)

        # ---------- DATE ----------
        elif "date" in text:

            today = datetime.now().strftime("%d %B %Y")
            speak("Today is " + today)

        # ---------- SHUTDOWN ----------
        elif "shutdown" in text:

            speak("Shutting down the computer")
            os.system("shutdown /s /t 1")

        # ---------- RESTART ----------
        elif "restart" in text:

            speak("Restarting the computer")
            os.system("shutdown /r /t 1")

        # ---------- THANK YOU ----------
        elif "thank you" in text:
            speak("You are welcome")

        # ---------- EXIT ----------
        elif "bye" in text or "exit" in text:

            speak("Goodbye. Have a nice day")
            break

        else:
            speak("I don't understand")

    except sr.UnknownValueError:
        speak("Please repeat")