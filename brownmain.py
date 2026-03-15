import os
import re
import sys
import threading
from datetime import datetime
import json
import pyautogui
import pyjokes
import pyttsx3
import speech_recognition as sr
import webbrowser
from groq import Groq
from pypdf import PdfReader
from PyQt5 import QtCore, QtGui
from PyQt5.QtWidgets import QApplication, QDialog

from brownMainGUI import Ui_brownmain


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
NOTE_FILE = os.path.join(BASE_DIR, "note.txt")
SCREENSHOT_FILE = os.path.join(BASE_DIR, "screenshot.png")
JSON_FILE = os.path.join(BASE_DIR, "knowledge.json")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
client = Groq(api_key=GROQ_API_KEY)


def speak(text):
    engine = pyttsx3.init("sapi5")
    engine.setProperty("rate", 180)
    print("Brown:", text)
    engine.say(text)
    engine.runAndWait()
    engine.stop()

def load_json_knowledge():
    if not os.path.exists(JSON_FILE):
        print("JSON knowledge file not found")
        return []

    try:
        with open(JSON_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as error:
        print("Error reading JSON knowledge:", error)
        return []

    if isinstance(data, dict):
        root = data.get("data", [])
    elif isinstance(data, list):
        root = data
    else:
        return []

    flattened = []

    def collect(node):
        if isinstance(node, dict):
            if {"title", "name", "description"}.issubset(node.keys()):
                flattened.append(
                    {
                        "title": str(node.get("title", "")).strip(),
                        "name": str(node.get("name", "")).strip(),
                        "description": str(node.get("description", "")).strip(),
                    }
                )

            for value in node.values():
                collect(value)

        elif isinstance(node, list):
            for item in node:
                collect(item)

    collect(root)
    return flattened

def search_json(query, data):
    if not data:
        return ""

    query_terms = {
        token
        for token in re.findall(r"[a-zA-Z0-9]+", query.lower())
        if len(token) >= 3
    }

    scored = []

    for item in data:
        title = str(item.get("title", ""))
        name = str(item.get("name", ""))
        description = str(item.get("description", ""))
        combined_text = f"{title} {name} {description}".lower()

        item_terms = set(re.findall(r"[a-zA-Z0-9]+", combined_text))
        score = len(query_terms.intersection(item_terms))

        if score > 0:
            scored.append(
                (
                    score,
                    f"Title: {title}\nName: {name}\nDescription: {description}",
                )
            )

    if scored:
        scored.sort(key=lambda x: x[0], reverse=True)
        return "\n\n".join(entry for _, entry in scored[:8])

    # If no match was found, provide a small default slice so Groq still has JSON context.
    fallback = []
    for item in data[:3]:
        fallback.append(
            "Title: {title}\nName: {name}\nDescription: {description}".format(
                title=str(item.get("title", "")),
                name=str(item.get("name", "")),
                description=str(item.get("description", "")),
            )
        )

    return "\n\n".join(fallback)

def load_pdf_text(folder=DATA_DIR):
    text = ""

    if not os.path.exists(folder):
        print("PDF folder not found")
        return ""

    files = os.listdir(folder)
    print("PDF files found:", files)

    for file_name in files:
        if not file_name.lower().endswith(".pdf"):
            continue

        path = os.path.join(folder, file_name)
        print("Reading:", path)

        try:
            reader = PdfReader(path)

            for page in reader.pages:
                content = page.extract_text()

                if content:
                    text += content + "\n"

        except Exception as error:
            print("Error reading", file_name, ":", error)

    return text


def search_pdf(query, text):
    sentences = text.split(".")
    results = []

    for sentence in sentences:
        if any(word in sentence.lower() for word in query.lower().split()):
            results.append(sentence)

    return " ".join(results[:25])


class brownmain(QDialog):
    log_signal = QtCore.pyqtSignal(str)
    close_signal = QtCore.pyqtSignal()
    state_signal = QtCore.pyqtSignal(str)

    def __init__(self):
        super().__init__()
        print("Setting up GUI")

        self.brownui = Ui_brownmain()
        self.brownui.setupUi(self)
        self.brownui.exitbutton.clicked.connect(self.close)
        self.brownui.plainTextEdit.setReadOnly(True)

        self.log_signal.connect(self.brownui.plainTextEdit.appendPlainText)
        self.close_signal.connect(self.close)
        self.state_signal.connect(self.update_visual_state)

        self.recognizer = sr.Recognizer()
        self.is_running = True
        self.assistant_started = False
        self.movies = {}
        self.pdf_knowledge = ""
        self.json_knowledge = []

        self.setup_movies()
        self.update_visual_state("idle")
        self.log("Brown GUI ready")

        QtCore.QTimer.singleShot(0, self.start_assistant)

    def start_assistant(self):
        if self.assistant_started:
            return

        self.assistant_started = True
        self.worker_thread = threading.Thread(target=self.run_assistant, daemon=True)
        self.worker_thread.start()

    def closeEvent(self, event):
        self.is_running = False
        super().closeEvent(event)

    def log(self, message):
        print(message)
        self.log_signal.emit(message)

    def extract_asset_path(self, widget):
        match = re.search(r"url\(([^)]+)\)", widget.styleSheet())

        if not match:
            return None

        return match.group(1).strip().strip('"').strip("'")

    def setup_movies(self):
        movie_targets = {
            "listening": self.brownui.listening,
            "recognizing": self.brownui.recognizing,
            "speaking": self.brownui.speaking,
        }

        for name, widget in movie_targets.items():
            asset_path = self.extract_asset_path(widget)

            if not asset_path or not os.path.exists(asset_path):
                self.log(f"Missing animation asset for {name}: {asset_path}")
                continue

            movie = QtGui.QMovie(asset_path)

            if movie.isValid():
                widget.setScaledContents(True)
                widget.setMovie(movie)
                self.movies[name] = movie
                movie.start()
            else:
                self.log(f"Invalid animation asset for {name}: {asset_path}")

    def update_visual_state(self, state):
        visible_by_state = {
            "idle": "listening",
            "listening": "listening",
            "recognizing": "recognizing",
            "speaking": "speaking",
        }

        active_name = visible_by_state.get(state, "listening")

        for name, widget in {
            "listening": self.brownui.listening,
            "recognizing": self.brownui.recognizing,
            "speaking": self.brownui.speaking,
        }.items():
            widget.setVisible(name == active_name)

            movie = self.movies.get(name)
            if not movie:
                continue

            if name == active_name:
                movie.start()
            else:
                movie.stop()
                movie.jumpToFrame(0)

    def say(self, message):
        self.state_signal.emit("speaking")
        self.log(f"Brown: {message}")
        speak(message)
        if self.is_running:
            self.state_signal.emit("listening")

    def wish(self):
        hour = datetime.now().hour

        if hour < 12:
            self.say("Good morning")
        elif hour < 18:
            self.say("Good afternoon")
        else:
            self.say("Good evening")

        self.say("I am Brown, your voice assistant")

    def ask_ai(self, query):
        relevant_pdf_text = search_pdf(query, self.pdf_knowledge)
        relevant_json_text = search_json(query, self.json_knowledge)

        has_pdf_context = bool(relevant_pdf_text.strip())
        has_json_context = bool(relevant_json_text.strip())

        if not has_pdf_context:
            relevant_pdf_text = "No relevant PDF context found."

        if not has_json_context:
            relevant_json_text = "No relevant JSON context found."

        self.log(
            f"Knowledge match -> JSON: {has_json_context}, PDF: {has_pdf_context}"
        )

        system_prompt = """
        You are Brown, a helpful voice assistant.

        Rules you must always follow:

        1. Your name is Brown.
        2. Never say you are Groq, Llama, an AI model, or any company.
        3. If someone asks your name say:
           \"I am Brown, your voice assistant.\"

        4. If someone asks who created you say:
           \"Artificial Intelligence development students created me.\"

        5. If someone asks about the college say:
           \"St. Joseph's Institute of Technology is a private engineering college in Chennai, Tamil Nadu. It was established in 2011 and is affiliated with Anna University. The institution focuses on engineering and emerging technology programs.\"

        6. If someone asks about the Artificial Intelligence and Data Science department say:
           \"The B.Tech Artificial Intelligence and Data Science program is a four year undergraduate engineering course that trains students in artificial intelligence technologies, machine learning, and data analysis to solve real world problems using intelligent systems.\"

        7. If someone asks who developed Brown say:
           \"Students from the Artificial Intelligence and Data Science department, Batch 2024 to 2028, built me. They are Ashlin John J, Manickavel P, Barath N, and Eramiya Vimalanathan.\"
        
        8. If someone asks who is babu manoharan or chairman say:
           \"Dr. Babu Manoharan is the Chairman of the St. Joseph’s Group of Institutions in Chennai. He oversees several colleges including St. Joseph’s Institute of Technology and St. Joseph’s College of Engineering. His leadership focuses on academic development, infrastructure growth, and student welfare."
        
        9. Use the provided knowledge context from both JSON and PDF when relevant.

        10. If JSON and PDF both have useful details, combine them in one coherent answer.

        11. If only one source is useful, answer from that source.

        12. If neither source has relevant details, answer from your own general knowledge.

        13. Always rewrite the final answer with clean grammar, clear wording, and natural spoken style.

        14. If someone asks about Priscilla, the Head of the Artificial Intelligence and Data Science department say:
            \"Dr. Priscilla is the Head of the Artificial Intelligence and Data Science department at St. Joseph's Institute of Technology. She leads the department in academic development, research activities, and the advancement of artificial intelligence and data science education.\"

        Speak naturally, clearly, and like a helpful voice assistant.
        """

        user_prompt = f"""
        Source Availability:
        JSON context available: {has_json_context}
        PDF context available: {has_pdf_context}

        JSON Knowledge Context:
        {relevant_json_text}

        PDF Knowledge Context:
        {relevant_pdf_text}

        User Question:
        {query}

        Please answer clearly and briefly. If context is missing, use your own knowledge and still provide a useful answer.
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        return response.choices[0].message.content

    def take_note(self):
        self.say("What should I write?")
        self.state_signal.emit("listening")

        with sr.Microphone() as source:
            audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)

        self.state_signal.emit("recognizing")
        self.log("Recognizing note...")
        note = self.recognizer.recognize_google(audio)

        with open(NOTE_FILE, "a", encoding="utf-8") as file_handle:
            file_handle.write(note + "\n")

        self.say("Note saved")

    def read_note(self):
        if not os.path.exists(NOTE_FILE):
            self.say("No notes found")
            return

        with open(NOTE_FILE, "r", encoding="utf-8") as file_handle:
            self.say(file_handle.read())

    def handle_command(self, text):
        if "brown" in text:
            query = text.replace("brown", "").strip()

            if not query:
                self.say("Yes, how can I help you?")
                return

            reply = self.ask_ai(query)
            self.say(reply)
            return

        if "hello" in text or "hi" in text:
            self.say("Hello, I am Brown")
            return

        if "play" in text:
            video = text.replace("play", "").strip()
            webbrowser.open(f"https://www.youtube.com/results?search_query={video}")
            self.say("Playing on YouTube")
            return

        if "open notepad" in text:
            self.say("Opening notepad")
            os.system("notepad")
            return

        if "open calculator" in text:
            self.say("Opening calculator")
            os.system("calc")
            return

        if "screenshot" in text:
            image = pyautogui.screenshot()
            image.save(SCREENSHOT_FILE)
            self.say("Screenshot taken")
            return

        if "tell joke" in text:
            self.say(pyjokes.get_joke())
            return

        if "take note" in text:
            self.take_note()
            return

        if "read note" in text:
            self.read_note()
            return

        if "time" in text:
            now = datetime.now().strftime("%I:%M %p")
            self.say("The time is " + now)
            return

        if "date" in text:
            today = datetime.now().strftime("%d %B %Y")
            self.say("Today is " + today)
            return

        if "shutdown" in text:
            self.say("Shutting down the computer")
            os.system("shutdown /s /t 1")
            return

        if "restart" in text:
            self.say("Restarting the computer")
            os.system("shutdown /r /t 1")
            return

        if "thank you" in text:
            self.say("You are welcome")
            return

        if "bye" in text or "exit" in text:
            self.say("Goodbye")
            self.is_running = False
            self.close_signal.emit()
            return

        self.say("I don't understand")

    def run_assistant(self):
        self.log("Loading JSON knowledge...")
        self.json_knowledge = load_json_knowledge()
        self.log(f"JSON knowledge loaded: {len(self.json_knowledge)} records")

        self.log("Loading PDF knowledge...")
        self.pdf_knowledge = load_pdf_text()
        self.log("PDF knowledge loaded")
        self.wish()

        while self.is_running:
            try:
                with sr.Microphone() as source:
                    self.state_signal.emit("listening")
                    self.log("Listening...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)

                self.state_signal.emit("recognizing")
                self.log("Recognizing...")
                text = self.recognizer.recognize_google(audio).lower()
                self.log(f"You: {text}")
                self.handle_command(text)

            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                self.say("Please repeat")
            except Exception as error:
                self.log(f"Error: {error}")
                self.say("Something went wrong")

        self.state_signal.emit("idle")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ui = brownmain()
    ui.show()
    sys.exit(app.exec_())