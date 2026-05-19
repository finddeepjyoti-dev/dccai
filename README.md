✅ README.md (for the GUI Light Theme Version)
markdown
# 🎙️ DCC Voice Assistant (GUI)

**DCC** is an offline voice‑controlled chatbot for Windows that listens for one of many wake words, then answers your questions with both **text in a window** and **spoken voice**.  
No internet required after the initial setup – everything runs locally.

---

## 🧠 What it does
- Listens for wake phrases like `"d c c"`, `"hey this is he"`, `"this is it"`, etc.
- When a wake word is detected, the assistant says *“Yes? I’m listening.”*
- You speak your question naturally.
- The AI (Ollama) generates a reply.
- The reply appears in a clean GUI and is spoken aloud using Windows text‑to‑speech.

---

## 🚀 Quick start

1. Install **Python 3.8+** from [python.org](https://www.python.org/downloads/).  
   ✅ Make sure to check **“Add Python to PATH”** during installation.

2. Install **Ollama** from [ollama.com](https://ollama.com/) and pull a model:  
   ```bash
   ollama pull llama3.2
Download the Vosk English model:

Go to alphacephei.com/vosk/models

Download vosk-model-small-en-us-0.15 (40 MB)

Extract it into your project folder so you have vosk-model-small-en-us-0.15/.

Install Python dependencies:

bash
pip install vosk sounddevice numpy requests
Copy the Python script dcc_gui.py (full code below) into your project folder.

Run the assistant:

bash
python dcc_gui.py
A window will open. Ollama must be running in the background.

🗣️ Wake words / triggers
Say any of the following to wake the assistant (case‑insensitive):

he

he this issue

her

heard this issue

hey this is he

hey this

dcc

d c c

this is he

this is it

this is you

this issue

this is

decision

this

You can mix them – for example, say "d c c" one time and "this is he" another.

🖥️ Using the GUI
Status bar shows what the assistant is doing:

🟢 Listening for wake word…

🎤 Heard: …

🔔 Wake word detected! Listening…

🧠 Thinking…

Chat history displays your spoken commands and DCC’s replies.

Voice output uses the default Windows voice (adjustable, see below).

📁 Project structure
text
dcc-chatbot/
├── dcc_gui.py                  ← the main application
├── vosk-model-small-en-us-0.15/   ← speech recognition model
└── README.md
🔧 Customisation
Change the AI model
Edit the line in dcc_gui.py:

python
OLLAMA_MODEL = "llama3.2"
to any other model you have pulled (mistral, tinyllama, etc.).

Change the voice / speed
The speech is produced by a PowerShell command. To use a different voice, modify _speak_windows():

python
ps_command = (
    'Add-Type -AssemblyName System.Speech; '
    '$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
    '$s.SelectVoice("Microsoft Zira Desktop"); '
    f'$s.Speak("{safe_text}")'
)
To see available voices, run in PowerShell:

powershell
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.GetInstalledVoices() | ForEach-Object { $_.VoiceInfo.Name }
Change the wake words
Edit the WAKE_PATTERNS list in the script – each element is a regular expression that is matched case‑insensitively.

❗ Troubleshooting
Problem	Solution
"No module named vosk"	Run pip install vosk again. Use python -m pip install vosk if needed.
"Ollama not running"	Start Ollama from the Start menu or run ollama serve in a terminal.
Wake word not detected	Speak clearly. Watch the status bar – it shows what the mic hears (🎤 Heard: ...). Adjust the microphone in Windows Sound Settings.
Assistant replies with nonsense or "it seems like just yes"	This was fixed in the latest version (single‑stream state machine). Ensure you are using the code provided here.
No voice output	The app uses Windows built‑in TTS (PowerShell). Your system must have a voice installed (all Windows 10/11 do). Check that your speakers are working.
Microphone not working	In Windows Settings > Sound > Input, make sure your microphone is selected and the volume bar moves when you speak.
Python version too old	You need Python 3.8 or newer. Upgrade from python.org.
Vosk model not found	Ensure the folder vosk-model-small-en-us-0.15 is directly inside your project folder and is spelled correctly.
📜 License
This project is free to use and modify for personal purposes.

Enjoy your voice‑controlled assistant!
Just say "d c c" or "this is he" to wake it up 😊

text

---

If you want the actual `dcc_gui.py` code included in the README or as a separate file, just let me know – I can provide the complete script again or embed it in the README.





give .readme file       🧰 What we’re going to build
A voice assistant named dcc

You wake it with “Hey DCC” or “Hey D C C”

It listens to your question, thinks, and answers with a natural voice

Everything runs offline (no internet needed after setup)

📦 STEP‑BY‑STEP GUIDE
1. Install Python (the programming language)
Go to the official Python website:
https://www.python.org/downloads/

Click the big yellow button that says Download Python 3.12.x (or whatever the latest 3.x version is).
If you see a button for “Add Python to PATH” during installation – make sure you check that box before clicking Install Now!

Run the downloaded installer and follow the on‑screen steps:

✅ Check “Add Python to PATH” (very important)

Click Install Now

Wait until the installation finishes.

Verify Python is installed:

Open the Command Prompt (on Windows) or Terminal (on Mac/Linux):
On Windows: press Win + R, type cmd, press Enter.
On Mac: press Cmd + Space, type “Terminal”, press Enter.

Type the following command and press Enter:

bash
python --version =====================================================================================================   1
You should see something like Python 3.12.3. If you get an error, try python3 --version instead.

2. Install VS Code (where we write the code)
Go to https://code.visualstudio.com/

Click Download for Windows (or your operating system).

Install VS Code with all default options.

Launch VS Code after installation.

3. Set up a project folder
Open VS Code.

Click File > Open Folder…

Create a new folder (e.g., on your Desktop) and name it dcc-chatbot.

Select that folder and click Select Folder (or Open).

Now you have an empty workspace.

4. Open the terminal inside VS Code
In VS Code, go to the top menu: Terminal > New Terminal

A terminal window will appear at the bottom of VS Code. All the following commands will be typed there.

5. Install the required Python packages
Copy each line one by one, paste it into the terminal, and press Enter. Wait for each to finish before typing the next.

bash
pip install vosk sounddevice pyttsx3 requests numpy    ====================================================================================== 2
If you get “pip not found”, try:

bash
python -m pip install vosk sounddevice pyttsx3 requests numpy     ======================================================================================= 2
(On Mac/Linux sometimes you need pip3 or python3 -m pip.)

You should see progress bars and a “Successfully installed…” message at the end.

6. Install Ollama (the brain of the chatbot)
Ollama will run a small AI model locally on your computer.

Go to https://ollama.com/  =================================== 3

Click Download (it should auto‑detect your OS).

Install the downloaded file (e.g., OllamaSetup.exe on Windows).

Once installed, open Ollama from your Start Menu / Applications. It will run silently in the background (you’ll see a small icon in the system tray).

Download an AI model:
Go back to your terminal (in VS Code) and type:

bash
ollama pull llama3.2    ==================================================================== 3 termi / VS
This downloads a 3‑4 GB file (so it needs some time). Wait until you see “success”.

Test Ollama:
In the terminal, run:

bash
ollama run llama3.2 ========================================================  4 termi / VS
You can type a test message (like “hello”) and press Enter. It should reply.
Exit by typing /bye and pressing Enter.

7. Download the speech recognition model (Vosk)
The chatbot needs a model to understand English speech.

Go to this link:
https://alphacephei.com/vosk/models  ======================================================== 5

Scroll down to “Vosk models” and find vosk-model-small-en-us-0.15 (about 40 MB).

Click the link to download the zip file.

Once downloaded, extract the zip:   ==================================================== 6

Right‑click the file > Extract All… (Windows)

Make sure you extract it inside the dcc-chatbot project folder we created earlier.

After extraction, you should have a folder named vosk-model-small-en-us-0.15 directly inside dcc-chatbot.
Don't rename it.

The folder structure should look like this:

text
dcc-chatbot/
├── vosk-model-small-en-us-0.15/
│   ├── am/
│   ├── conf/
│   ├── graph/
│   ├── ivector/
│   ├── ... (many files)
└── (we will add dcc.py now)
8. Create the chatbot Python file
In VS Code, click the New File icon (a little sheet with a plus) or go to File > New File.

Save it immediately: File > Save As…
Give it the name dcc.py (exactly like that) and save it inside the dcc-chatbot folder.

Now copy the entire code below and paste it into your dcc.py file.                                                                Save the file (Ctrl+S or File > Save).

9. Run your voice chatbot
Make sure Ollama is running:

Look for the Ollama icon in your system tray (near the clock). If it’s not there, open Ollama from your Start Menu.

In the VS Code terminal, make sure you are inside the project folder.
(If not, type cd dcc-chatbot and press Enter.)

Type this command and press Enter:

bash
python dcc.py       ========================================================               7
(If that fails, try python3 dcc.py)

The program will:

Say “Hello! I am DCC. Say 'Hey D C C' to talk to me.”

Then it will print “Listening for wake word: 'Hey D C C' ...”

Use your microphone:

Clearly say “Hey D C C” (pronounced “Hey D C C” or “Hey DCC”).

The assistant will reply “Yes? I’m listening.”

Now say your question, e.g. “What is the capital of France?”

Wait a few seconds – it will speak the answer back to you.

To stop the program, press Ctrl+C in the terminal.

🔧 If something doesn’t work – common fixes
Problem	Solution
“No module named vosk”	Run pip install vosk again. Make sure you’re using the same Python where pip installed it. Try python -m pip install vosk
“Ollama is not running”	Start Ollama from the Start Menu. Wait until it says “serving” in its logs. Or run ollama serve in a separate terminal.
Wake word not detected	Speak clearly and at a normal volume. Try “Hey DCC” (spelled together). Make sure your microphone is not muted and is the default recording device.
Microphone not working	Check your system sound settings. In VS Code, you might need to select the correct microphone. On Windows, go to Settings > Sound > Input and test.
Robot voice doesn’t speak	Make sure your speakers/headphones are on. The TTS engine uses your default audio output.
“command not found: pip”	Use python -m pip instead of just pip. Example: python -m pip install vosk
Python version too old	You need Python 3.8 or higher. Upgrade from python.org.
Vosk model not found	Check that the folder vosk-model-small-en-us-0.15 is directly inside your dcc-chatbot folder (not inside another folder).