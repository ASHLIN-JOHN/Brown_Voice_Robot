import speech_recognition as sr
import os
import pyautogui
import pyjokes
import webbrowser
import pyttsx3
from pypdf import PdfReader
from datetime import datetime
from groq import Groq

# ---------- GROQ ----------
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
client = Groq(api_key=GROQ_API_KEY)

# ---------- SPEECH ENGINE ----------


def speak(text):
    engine = pyttsx3.init('sapi5')
    engine.setProperty('rate', 180)
    print("Brown:", text)
    engine.say(text)
    engine.runAndWait()
    engine.stop()

# ---------- SPEECH RECOGNITION ----------
r = sr.Recognizer()

# ---------- LOAD PDF ----------
def load_pdf_text(folder="data"):

    text = ""

    if not os.path.exists(folder):
        print("PDF folder not found")
        return ""

    files = os.listdir(folder)

    print("PDF files found:", files)

    for file in files:

        if file.lower().endswith(".pdf"):

            path = os.path.join(folder, file)
            print("Reading:", path)

            try:
                reader = PdfReader(path)

                for page in reader.pages:

                    content = page.extract_text()

                    if content:
                        text += content + "\n"

            except Exception as e:
                print("Error reading", file, ":", e)

    return text

# ---------- SEARCH RELEVANT PDF TEXT ----------
def search_pdf(query, text):

    sentences = text.split(".")
    results = []

    for s in sentences:

        if any(word in s.lower() for word in query.lower().split()):
            results.append(s)

    return " ".join(results[:25])


# ---------- GREETING ----------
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

# ---------- LOAD KNOWLEDGE ----------
print("Loading PDF knowledge...")
pdf_knowledge = load_pdf_text()
print("PDF knowledge loaded")


# ---------- AI ----------
def ask_ai(query):

    relevant_text = search_pdf(query, pdf_knowledge)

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
       "Students from the Artificial Intelligence and Data Science department, Batch 2024 to 2028, built me. They are Ashlin John J, Manickavel P, Barath N, and Eramiya Vimalanathan."

    8. If the question relates to study material provided, answer using the study material.

    9. If the answer is not found in the study material, answer normally using general knowledge.
    
    10. If someone asks about Priscilla, the Head of the Artificial Intelligence and Data Science department say:
   "Dr. Priscilla is the Head of the Artificial Intelligence and Data Science department at St. Joseph's Institute of Technology. She leads the department in academic development, research activities, and the advancement of artificial intelligence and data science education."
    
    Speak naturally, clearly, and like a helpful voice assistant.
    """

    user_prompt = f"""
Study Material:
{relevant_text}

User Question:
{query}

Answer clearly and briefly.
"""

    response = client.chat.completions.create(

        model="llama-3.3-70b-versatile",

        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

    )

    return response.choices[0].message.content


# ---------- MAIN LOOP ----------
while True:

    with sr.Microphone() as source:

        print("Listening...")
        r.adjust_for_ambient_noise(source)

        audio = r.listen(source)

    try:

        text = r.recognize_google(audio).lower()
        print("You:", text)

        # ---------- AI ----------
        if "brown" in text:

            query = text.replace("brown", "").strip()

            if query == "":
                speak("Yes, how can I help you?")

            else:

                reply = ask_ai(query)
                speak(reply)

        # ---------- GREETING ----------
        elif "hello" in text or "hi" in text:
            speak("Hello, I am Brown")

        # ---------- YOUTUBE ----------
        elif "play" in text:

            video = text.replace("play", "")
            webbrowser.open(f"https://www.youtube.com/results?search_query={video}")

            speak("Playing on YouTube")

        # ---------- OPEN APPS ----------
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

        # ---------- NOTE ----------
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

            speak("Goodbye")
            break

        else:
            speak("I don't understand")

    except sr.UnknownValueError:

        speak("Please repeat")