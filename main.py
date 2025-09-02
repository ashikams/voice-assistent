import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import os
import pyjokes
import smtplib
from email.message import EmailMessage
import random
import threading
import time
import re

def speak(text):
    print(f"Assistant: {text}")
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except:
        print("Speech output not supported in Colab.")

def wish_user():
    hour = int(datetime.datetime.now().hour)
    if hour < 12:
        speak("Good Morning!")
    elif hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")
    speak("I am your voice assistant. How can I help you today?")
    
def take_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.pause_threshold = 1
        audio = r.listen(source)
    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language='en-in')
        print(f"You: {query}")
    except sr.UnknownValueError:
        speak("Sorry, I did not catch that. Could you please repeat?")
        return ""
    except sr.RequestError:
        speak("Sorry, I am having trouble connecting to the speech service.")
        return ""
    return query.lower()

def send_email():
    speak("Who is the recipient? Please provide the email address.")
    recipient = take_command()
    if not recipient:
        speak("No recipient provided. Email cancelled.")
        return
    speak("What is the subject?")
    subject = take_command()
    if not subject:
        speak("No subject provided. Email cancelled.")
        return
    speak("What should I say in the email?")
    body = take_command()
    if not body:
        speak("No message provided. Email cancelled.")
        return
    # You may want to use your own email and app password here
    sender_email = "2004288niruniranjan@gmail.com"
    sender_password = "Change@2016"
    try:
        msg = EmailMessage()
        msg['From'] = sender_email
        msg['To'] = recipient
        msg['Subject'] = subject
        msg.set_content(body)
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, sender_password)
            smtp.send_message(msg)
        speak("Email sent successfully!")
    except Exception as e:
        speak(f"Sorry, I couldn't send the email. {str(e)}")

def suggest_movie():
    movies = [
        "The Shawshank Redemption",
        "The Godfather",
        "The Dark Knight",
        "Pulp Fiction",
        "Forrest Gump",
        "Inception",
        "Fight Club",
        "The Matrix",
        "Interstellar",
        "Parasite",
        "The Lord of the Rings: The Return of the King",
        "The Lion King",
        "Gladiator",
        "Titanic",
        "Avengers: Endgame",
        "Joker",
        "Coco",
        "Spirited Away",
        "Whiplash",
        "The Prestige"
    ]
    movie = random.choice(movies)
    speak(f"I recommend you watch: {movie}")

def suggest_song():
    songs = [
        "Bohemian Rhapsody by Queen",
        "Imagine by John Lennon",
        "Shape of You by Ed Sheeran",
        "Blinding Lights by The Weeknd",
        "Billie Jean by Michael Jackson",
        "Smells Like Teen Spirit by Nirvana",
        "Rolling in the Deep by Adele",
        "Hotel California by Eagles",
        "Hey Jude by The Beatles",
        "Uptown Funk by Mark Ronson ft. Bruno Mars",
        "Let It Go from Frozen",
        "Hallelujah by Leonard Cohen",
        "Despacito by Luis Fonsi ft. Daddy Yankee",
        "Stairway to Heaven by Led Zeppelin",
        "Shallow by Lady Gaga & Bradley Cooper",
        "Perfect by Ed Sheeran",
        "Lose Yourself by Eminem",
        "Counting Stars by OneRepublic",
        "All of Me by John Legend",
        "Senorita by Shawn Mendes & Camila Cabello"
    ]
    song = random.choice(songs)
    speak(f"Here's a song you might like: {song}")

def set_reminder():
    speak("What should I remind you about?")
    reminder = take_command()
    if not reminder:
        speak("No reminder message provided. Reminder cancelled.")
        return
    speak("In how many minutes should I remind you?")
    try:
        minutes = take_command()
        minutes = float(''.join([c for c in minutes if c.isdigit() or c == '.']))
    except Exception:
        speak("Sorry, I couldn't understand the time. Reminder cancelled.")
        return
    seconds = int(minutes * 60)
    def notify():
        speak(f"Reminder: {reminder}")
    speak(f"Okay, I will remind you in {minutes} minutes.")
    timer = threading.Timer(seconds, notify)
    timer.start()

def set_alarm():
    speak("At what time should I set the alarm? Please say the time in 24-hour format, for example, 14:30.")
    alarm_time = take_command()
    if not alarm_time:
        speak("No time provided. Alarm cancelled.")
        return
    try:
        # Extract HH:MM from the spoken input
        match = re.search(r'(\d{1,2}):(\d{2})', alarm_time)
        if not match:
            speak("Sorry, I couldn't understand the time format. Please use HH:MM 24-hour format.")
            return
        hour, minute = int(match.group(1)), int(match.group(2))
        now = datetime.datetime.now()
        alarm_dt = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if alarm_dt < now:
            alarm_dt += datetime.timedelta(days=1)  # Set for next day if time has passed
        seconds_until_alarm = (alarm_dt - now).total_seconds()
    except Exception:
        speak("Sorry, I couldn't process the time. Alarm cancelled.")
        return
    def notify():
        speak(f"Alarm! It's {hour:02d}:{minute:02d} now.")
    speak(f"Alarm set for {hour:02d}:{minute:02d}.")
    timer = threading.Timer(seconds_until_alarm, notify)
    timer.start()

def take_note():
    speak("What would you like me to note down?")
    note = take_command()
    if not note:
        speak("No note provided. Note cancelled.")
        return
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    try:
        with open('notes.txt', 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {note}\n")
        speak("Note saved.")
    except Exception as e:
        speak(f"Sorry, I couldn't save the note. {str(e)}")

def run_assistant():
    wish_user()
    while True:
        query = take_command()
        if not query:
            continue
        if 'wikipedia' in query:
            speak("Searching Wikipedia...")
            query = query.replace("wikipedia", "")
            try:
                result = wikipedia.summary(query, sentences=2)
                speak("According to Wikipedia:")
                speak(result)
            except:
                speak("Sorry, I couldn't find anything.")

        elif 'open youtube' in query:
            speak("Opening YouTube...")
            print("Opening YouTube...")
            webbrowser.open("https://www.youtube.com")

        elif 'open google' in query:
            speak("Opening Google...")
            print("Opening Google...")
            webbrowser.open("https://www.google.com")

        elif 'time' in query:
            strTime = datetime.datetime.now().strftime("%H:%M:%S")
            speak(f"The current time is {strTime}")

        elif 'joke' in query:
            joke = pyjokes.get_joke()
            speak(joke)

        elif 'send email' in query or 'write an email' in query:
            send_email()

        elif 'suggest a movie' in query or 'movie recommendation' in query or 'recommend a movie' in query:
            suggest_movie()

        elif 'suggest a song' in query or 'song recommendation' in query or 'recommend a song' in query:
            suggest_song()

        elif 'set a reminder' in query or 'remind me' in query or 'reminder' in query:
            set_reminder()

        elif 'set an alarm' in query or 'alarm for' in query or 'alarm' in query:
            set_alarm()

        elif 'take a note' in query or 'note this' in query or 'note' in query:
            take_note()

        elif 'exit' in query or 'bye' in query:
            speak("Goodbye! Have a nice day!")
            break

        else:
            speak("Sorry, I didn't understand that. Try again.")

if __name__ == "__main__":
    run_assistant()
    


