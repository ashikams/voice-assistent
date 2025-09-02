from flask import Flask, render_template_string, request, session
import main

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Needed for session

HTML = '''
<!doctype html>
<html>
<head>
<title>Voice Assistant Web</title>
<style>
body {
  font-family: 'Segoe UI', 'Roboto', Arial, sans-serif;
  background: linear-gradient(135deg, #e0e7ff 0%, #fbc2eb 100%);
  min-height: 100vh;
  margin: 0;
}
#chatbox {
  background: rgba(255,255,255,0.95);
  max-width: 600px;
  margin: 48px auto;
  border-radius: 18px;
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.18);
  padding: 32px 28px 24px 28px;
  border: 1px solid #e0e7ff;
}
#chatbox h2 {
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 12px 0;
  border-radius: 12px;
  margin-bottom: 18px;
  text-align: center;
  font-weight: 600;
  letter-spacing: 1px;
  box-shadow: 0 2px 8px #bdbdbd33;
}
#log {
  height: 340px;
  overflow-y: auto;
  border-radius: 10px;
  background: linear-gradient(120deg, #f8fafc 60%, #e0e7ff 100%);
  padding: 18px 14px 18px 18px;
  margin-bottom: 20px;
  box-shadow: 0 2px 8px #bdbdbd22;
  border: 1px solid #e0e7ff;
}
.user {
  color: #4f46e5;
  margin-bottom: 6px;
  font-weight: 500;
  font-size: 1.08em;
}
.assistant {
  color: #22223b;
  margin-bottom: 14px;
  font-size: 1.08em;
  background: linear-gradient(90deg, #fbc2eb 0%, #a6c1ee 100%);
  border-radius: 8px;
  padding: 7px 12px;
  display: inline-block;
  box-shadow: 0 1px 4px #bdbdbd22;
}
#inputrow {
  display: flex;
  gap: 10px;
  margin-top: 8px;
}
#command {
  flex: 1;
  padding: 10px 12px;
  border-radius: 8px;
  border: 1.5px solid #a6c1ee;
  font-size: 1.08em;
  background: #f8fafc;
  transition: border 0.2s;
}
#command:focus {
  border: 1.5px solid #764ba2;
  outline: none;
}
button {
  padding: 10px 20px;
  border-radius: 8px;
  border: none;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  font-size: 1.08em;
  font-weight: 500;
  cursor: pointer;
  box-shadow: 0 2px 8px #bdbdbd33;
  transition: background 0.2s, box-shadow 0.2s;
}
button:active {
  background: linear-gradient(90deg, #764ba2 0%, #667eea 100%);
  box-shadow: 0 1px 4px #bdbdbd22;
}
button:disabled {
  background: #bdbdbd;
  cursor: not-allowed;
}
#reminderbox {
  margin-top: 24px;
}
#reminderbox h3 {
  font-size: 1.2em;
  margin-bottom: 12px;
  color: #22223b;
}
#reminderlist {
  list-style-type: none;
  padding: 0;
}
#reminderlist li {
  background: #e0f7fa;
  margin-bottom: 10px;
  padding: 10px;
  border-radius: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 1em;
  color: #00695c;
  position: relative;
}
#reminderlist li::before {
  content: '⏰';
  position: absolute;
  left: 10px;
  font-size: 1.2em;
}
::-webkit-scrollbar {
  width: 8px;
  background: #e0e7ff;
  border-radius: 8px;
}
::-webkit-scrollbar-thumb {
  background: #a6c1ee;
  border-radius: 8px;
}
</style>
</head>
<body>
<div id="chatbox">
  <h2>Voice Assistant Web Chat</h2>
  <div id="log">{% for msg in chat_log %}
    <div class="user"><b>You:</b> {{ msg[0] }}</div>
    <div class="assistant"><b>Assistant:</b> {{ msg[1] }}</div>
  {% endfor %}</div>
  <form id="chatform" method="post" autocomplete="off">
    <div id="inputrow">
      <input name="command" id="command" placeholder="Type or speak your command..." autofocus autocomplete="off">
      <button type="button" id="speakbtn">🎤 Speak</button>
    </div>
  </form>
  <div id="reminderbox">
    <h3>Reminders/Alarms</h3>
    <ul id="reminderlist">
      {% for r in reminders %}
        <li data-time="{{ r['time'] }}" data-message="{{ r['message'] }}">⏰ {{ r['time'] }} - {{ r['message'] }}</li>
      {% endfor %}</ul>
  </div>
</div>
<script>
// Voice input
const speakBtn = document.getElementById('speakbtn');
const commandInput = document.getElementById('command');
const chatForm = document.getElementById('chatform');
let recognizing = false;
let recognition;
if ('webkitSpeechRecognition' in window) {
  recognition = new webkitSpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.lang = 'en-US';
  recognition.onresult = function(event) {
    commandInput.value = event.results[0][0].transcript;
    recognizing = false;
    // Automatically submit the form after speech ends
    chatForm.requestSubmit();
  };
  recognition.onend = function() { recognizing = false; };
  speakBtn.onclick = function(e) {
    e.preventDefault();
    if (recognizing) {
      recognition.stop();
      recognizing = false;
    } else {
      recognition.start();
      recognizing = true;
    }
  };
} else {
  speakBtn.disabled = true;
  speakBtn.textContent = 'No Mic';
}
// Voice output for assistant
function speakText(text) {
  if ('speechSynthesis' in window) {
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'en-US';
    window.speechSynthesis.speak(utter);
  }
}
// Reminder/Alarm notification
function checkReminders() {
  const now = new Date();
  const pad = n => n.toString().padStart(2, '0');
  const current = pad(now.getHours()) + ':' + pad(now.getMinutes());
  const reminderList = document.querySelectorAll('#reminderlist li');
  reminderList.forEach(function(item) {
    if (!item.dataset.triggered && item.dataset.time === current) {
      item.dataset.triggered = '1';
      alert('⏰ ' + item.dataset.message);
      speakText('Reminder: ' + item.dataset.message);
    }
  });
}
setInterval(checkReminders, 60000); // check every minute
// Speak the last assistant message and handle open url
window.onload = function() {
  const logDiv = document.getElementById('log');
  const assistantMsgs = logDiv.getElementsByClassName('assistant');
  if (assistantMsgs.length > 0) {
    const lastMsgDiv = assistantMsgs[assistantMsgs.length-1];
    let lastMsg = lastMsgDiv.textContent.replace('Assistant:', '').trim();
    if (lastMsg.startsWith('_OPEN_URL_')) {
      const url = lastMsg.replace('_OPEN_URL_', '').trim();
      // Show a friendly message in the chat
      lastMsgDiv.textContent = 'Assistant: Opening website...';
      speakText('Opening website');
      window.open(url, '_blank');
    } else if (lastMsg) {
      speakText(lastMsg);
    }
  }
}
// Allow Enter key to submit the form
commandInput.addEventListener('keydown', function(e) {
  if (e.key === 'Enter') {
    chatForm.requestSubmit();
    e.preventDefault();
  }
});
// Handle special responses from the assistant
const originalFetch = window.fetch;
window.fetch = function(...args) {
  return originalFetch(...args).then(response => {
    if (response.ok) {
      return response.json().then(data => {
        if (data.response && data.response.startsWith('_OPEN_URL_')) {
          const url = data.response.split('_OPEN_URL_')[1];
          window.open(url, '_blank');
          return new Response(JSON.stringify({}));
        }
        return data;
      });
    }
    return response;
  });
};
</script>
</body>
</html>
'''

def process_command(query):
    query = query.lower()
    import re
    # Interactive reminder/alarm setting
    if session.get('pending_reminder') == 'time':
        # User just provided the time
        import datetime
        time_input = query.strip()
        try:
            t = datetime.datetime.strptime(time_input, "%H:%M")
            display_time = t.strftime("%H:%M")
        except Exception:
            display_time = time_input
        session['reminder_time'] = display_time
        session['pending_reminder'] = 'message'
        session.modified = True
        return "What should I remind you about?"
    elif session.get('pending_reminder') == 'message':
        # User just provided the message
        time_str = session.pop('reminder_time', None)
        message = query.strip()
        if time_str and message:
            if 'reminders' not in session:
                session['reminders'] = []
            # Always store as HH:MM 24-hour format
            import datetime
            try:
                t = datetime.datetime.strptime(time_str, "%H:%M")
                display_time = t.strftime("%H:%M")
            except Exception:
                display_time = time_str
            session['reminders'].append({'time': display_time, 'message': message})
            session['pending_reminder'] = None
            session.modified = True
            return f"Reminder/Alarm set for {display_time} with message: {message}"
        else:
            session['pending_reminder'] = None
            return "Sorry, I couldn't set the reminder. Please try again."
    # Pattern for direct reminder/alarm
    reminder_match = re.match(r"set (a )?(reminder|alarm) for (\d{1,2}:\d{2}) ?(.*)", query)
    if reminder_match:
        time_str = reminder_match.group(3)
        # Convert to 24-hour format with leading zero if needed
        import datetime
        try:
            t = datetime.datetime.strptime(time_str, "%H:%M")
            display_time = t.strftime("%H:%M")
        except Exception:
            display_time = time_str
        message = reminder_match.group(4) or ("It's time!")
        if 'reminders' not in session:
            session['reminders'] = []
        session['reminders'].append({'time': display_time, 'message': message, 'type': 'reminder'})
        session.modified = True
        return f"Reminder set for {display_time} with message: {message}"
    if 'set a reminder' in query or 'remind me' in query or 'reminder' in query:
        session['pending_reminder'] = 'time'
        session.modified = True
        return "At what time should I remind you? (Please use HH:MM format)"
    if 'wikipedia' in query:
        query = query.replace("wikipedia", "")
        try:
            result = main.wikipedia.summary(query, sentences=2)
            return f"According to Wikipedia: {result}"
        except:
            return "Sorry, I couldn't find anything."
    elif 'open youtube' in query:
        return "_OPEN_URL_https://www.youtube.com"
    elif 'open google' in query:
        return "_OPEN_URL_https://www.google.com"
    elif 'time' in query:
        strTime = main.datetime.datetime.now().strftime("%H:%M:%S")
        return f"The current time is {strTime}"
    elif 'date' in query or 'today' in query:
        today = main.datetime.datetime.now().strftime("%Y-%m-%d")
        return f"Today's date is {today}"

    elif 'joke' in query:
        jokes = [
            "I looked at my bank account and laughed harder than any joke.",
            "I cleaned my room so well...now I can't find anything.",
            "I told a joke in class—now I'm the assignment.",
            "Some people grow through pain, I just collect trauma like Pokémon.",
            "I downloaded a happiness app, my phone caught a virus."
        ]
        import random
        return random.choice(jokes)

    elif 'weather' in query:
        import requests
        api_key = "0230465dc1c3cf49ed599846028b2f59"  # Replace with your OpenWeatherMap API key
        # Try to extract city from query
        import re
        match = re.search(r"weather in ([a-zA-Z ]+)", query)
        if match:
            city = match.group(1).strip()
        else:
            city = "Mysore"  # Default city
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        try:
            response = requests.get(url)
            data = response.json()
            if data.get("cod") != 200:
                return f"Sorry, I couldn't get the weather for {city}."
            weather_desc = data["weather"][0]["description"].capitalize()
            temp = data["main"]["temp"]
            return f"The weather in {city} is {weather_desc} with a temperature of {temp}°C."
        except Exception as e:
            return "Sorry, I couldn't fetch the weather right now."

    elif 'send email' in query or 'write an email' in query:
        return "Email feature not supported in web version."
    elif (
        'set an alarm' in query or 'alarm for' in query or 'alarm' in query or 'set alarm' in query
    ):
        return "To set an alarm, type: set an alarm for HH:MM [message]"
    elif (
        'set a reminder' in query or 'remind me' in query or 'reminder' in query
    ):
        return "To set a reminder, type: set a reminder for HH:MM [message]"
    elif (
        'take a note' in query or 'note this' in query or 'note' in query
    ):
        return "Note-taking feature is not supported in the web version."
    elif 'suggest a movie' in query or 'movie recommendation' in query or 'recommend a movie' in query:
        movies = [
            "The Shawshank Redemption", "The Godfather", "The Dark Knight", "Pulp Fiction", "Forrest Gump",
            "Inception", "Fight Club", "The Matrix", "Interstellar", "Parasite", "The Lord of the Rings: The Return of the King",
            "The Lion King", "Gladiator", "Titanic", "Avengers: Endgame", "Joker", "Coco", "Spirited Away", "Whiplash", "The Prestige"
        ]
        import random
        return f"I recommend you watch: {random.choice(movies)}"
    elif 'suggest a song' in query or 'song recommendation' in query or 'recommend a song' in query:
        songs = [
            "Bohemian Rhapsody by Queen", "Imagine by John Lennon", "Shape of You by Ed Sheeran", "Blinding Lights by The Weeknd",
            "Billie Jean by Michael Jackson", "Smells Like Teen Spirit by Nirvana", "Rolling in the Deep by Adele",
            "Hotel California by Eagles", "Hey Jude by The Beatles", "Uptown Funk by Mark Ronson ft. Bruno Mars",
            "Let It Go from Frozen", "Hallelujah by Leonard Cohen", "Despacito by Luis Fonsi ft. Daddy Yankee",
            "Stairway to Heaven by Led Zeppelin", "Shallow by Lady Gaga & Bradley Cooper", "Perfect by Ed Sheeran",
            "Lose Yourself by Eminem", "Counting Stars by OneRepublic", "All of Me by John Legend", "Senorita by Shawn Mendes & Camila Cabello"
        ]
        import random
        return f"Here's a song you might like: {random.choice(songs)}"
    elif 'exit' in query or 'bye' in query:
        return "Thank you! Have a nice day!"
    else:
        return "Sorry, I didn't understand that. Try again."

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'chat_log' not in session:
        session['chat_log'] = []
    if 'reminders' not in session:
        session['reminders'] = []
    chat_log = session['chat_log']
    reminders = session['reminders']
    if request.method == 'POST':
        command = request.form.get('command', '')
        response = process_command(command)
        chat_log.append((command, response))
        session['chat_log'] = chat_log
    # Format reminders/alarms for display: show time as HH:MM for both
    for r in reminders:
        try:
            import datetime
            t = datetime.datetime.strptime(r['time'], "%H:%M")
            r['time'] = t.strftime("%H:%M")
        except Exception:
            pass
    return render_template_string(HTML, chat_log=chat_log, reminders=reminders)

if __name__ == '__main__':
    app.run(debug=True)
