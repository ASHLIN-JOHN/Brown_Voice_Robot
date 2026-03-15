import pyttsx3

engine = pyttsx3.init()

voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)  # choose Tamil voice index

engine.say("வணக்கம் நான் Brown உங்கள் உதவியாளர்")
engine.runAndWait()