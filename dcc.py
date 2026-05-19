#!/usr/bin/env python3
"""
dcc - Voice chatbot with Tkinter GUI (Light Theme, fixed listening)
Triggers: he, hey this is he, d c c, this, decision, etc.
Uses Vosk, Ollama, Windows built‑in TTS.
"""

import json
import queue
import re
import sys
import subprocess
import threading
import tkinter as tk
from tkinter import scrolledtext
import time

import numpy as np
import sounddevice as sd
import vosk
import requests

# ================= CONFIGURATION =================
VOSK_MODEL_PATH = "vosk-model-small-en-us-0.15"
OLLAMA_API_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"
COMMAND_TIMEOUT = 8   # seconds to speak a command after wake

# All wake triggers (case‑insensitive)
WAKE_PATTERNS = [
    r"\bhe\b",
    r"he\s+this\s+issue",
    r"\bher\b",
    r"heard\s+this\s+issue",
    r"hey\s+this\s+is\s+he",
    r"hey\s+this",
    r"\bdcc\b",
    r"d\s+c\s+c",
    r"this\s+is\s+he",
    r"this\s+is\s+it",
    r"this\s+is\s+you",
    r"this\s+issue",
    r"this\s+is",
    r"\bdecision\b",
    r"\bthis\b",
]
WAKE_WORDS_PATTERN = "|".join(f"({p})" for p in WAKE_PATTERNS)
# =================================================

# Queues for thread‑safe GUI & TTS updates
gui_queue = queue.Queue()
tts_queue = queue.Queue()

class DCCApp:
    def __init__(self, root):
        self.root = root
        root.title("DCC Voice Assistant")
        root.geometry("700x600")

        # ---------- LIGHT THEME COLORS ----------
        BG_COLOR = "#f0f0f0"
        TEXT_COLOR = "#333333"
        CHAT_BG = "#ffffff"
        ACCENT_COLOR = "#0078d4"
        STATUS_COLOR = "#555555"

        root.configure(bg=BG_COLOR)

        # Header
        header = tk.Label(root, text="DCC Voice Assistant",
                          font=("Segoe UI", 18, "bold"), fg=ACCENT_COLOR, bg=BG_COLOR)
        header.pack(pady=(15, 5))

        # Status
        self.status_var = tk.StringVar(value="🟢 Ready")
        tk.Label(root, textvariable=self.status_var, font=("Segoe UI", 12),
                 fg=STATUS_COLOR, bg=BG_COLOR).pack(pady=5)

        # Chat history
        self.chat_history = scrolledtext.ScrolledText(
            root, wrap=tk.WORD, width=80, height=22,
            font=("Consolas", 10), bg=CHAT_BG, fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR, relief=tk.FLAT, borderwidth=1,
            highlightthickness=1, highlightbackground="#ccc"
        )
        self.chat_history.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        self.chat_history.config(state=tk.DISABLED)

        # Bottom hint
        tk.Label(root, text="Say any wake word (e.g., 'hey this is he', 'd c c', 'this') ...",
                 font=("Segoe UI", 9), fg="#888888", bg=BG_COLOR).pack(pady=(0, 10))

        self.running = True

        # Start background threads
        threading.Thread(target=self.voice_loop, daemon=True).start()
        threading.Thread(target=self.tts_worker, daemon=True).start()

        self.process_gui_queue()

    # ------------------- GUI updates -------------------
    def process_gui_queue(self):
        try:
            while True:
                msg = gui_queue.get_nowait()
                self.update_gui(msg)
        except queue.Empty:
            pass
        self.root.after(100, self.process_gui_queue)

    def update_gui(self, msg):
        msg_type = msg.get("type")
        if msg_type == "status":
            self.status_var.set(msg["text"])
        elif msg_type == "chat":
            self.chat_history.config(state=tk.NORMAL)
            self.chat_history.insert(tk.END, msg["text"] + "\n")
            self.chat_history.see(tk.END)
            self.chat_history.config(state=tk.DISABLED)

    # ------------------- Voice loop (single stream, state machine) -------------------
    def voice_loop(self):
        gui_queue.put({"type": "status", "text": "⏳ Loading speech model..."})
        model = vosk.Model(VOSK_MODEL_PATH)

        # Check Ollama
        try:
            requests.get("http://localhost:11434/api/tags", timeout=3)
        except Exception:
            gui_queue.put({"type": "status", "text": "❌ Ollama not running"})
            return

        tts_queue.put("Hello! I am DCC. Say something like 'd c c' to wake me up.")
        gui_queue.put({"type": "status", "text": "🟢 Listening for wake word..."})

        # Audio queue & stream
        q = queue.Queue()
        def audio_callback(indata, frames, time, status):
            q.put(bytes(indata))

        samplerate = 16000
        rec = vosk.KaldiRecognizer(model, samplerate)
        rec.SetWords(False)

        state = "WAIT_WAKE"   # or "CAPTURE"
        command_start = 0.0   # timestamp when we started waiting for command

        with sd.InputStream(samplerate=samplerate, blocksize=8000,
                            dtype='int16', channels=1, callback=audio_callback):
            while self.running:
                data = q.get()
                if rec.AcceptWaveform(data):
                    # Final result (phrase finished)
                    result = json.loads(rec.Result())
                    text = result.get("text", "").lower().strip()

                    if state == "WAIT_WAKE":
                        if text:
                            gui_queue.put({"type": "status", "text": f"🎤 Heard: {text}"})
                        if re.search(WAKE_WORDS_PATTERN, text, re.IGNORECASE):
                            # Wake word detected → switch state
                            state = "CAPTURE"
                            command_start = time.time()
                            gui_queue.put({"type": "status", "text": "🔔 Wake word! I'm listening..."})
                            tts_queue.put("Yes? I'm listening.")
                            # do NOT use this text as a command

                    elif state == "CAPTURE":
                        # We received a phrase after the wake word
                        command = self.clean_command(text)
                        if command:
                            gui_queue.put({"type": "chat", "text": f"🗣️ You: {command}"})
                            gui_queue.put({"type": "status", "text": "🧠 Thinking..."})
                            reply = self.query_ollama(command)
                            gui_queue.put({"type": "chat", "text": f"🤖 DCC: {reply}"})
                            tts_queue.put(reply)
                        else:
                            tts_queue.put("I didn't catch that. Let's try again.")
                        # Back to waiting for wake word
                        state = "WAIT_WAKE"
                        gui_queue.put({"type": "status", "text": "🟢 Listening for wake word..."})

                # Check for timeout while waiting for command
                if state == "CAPTURE" and (time.time() - command_start) > COMMAND_TIMEOUT:
                    # Grab whatever partial result is available
                    partial = json.loads(rec.PartialResult())
                    partial_text = partial.get("partial", "").lower().strip()
                    command = self.clean_command(partial_text)
                    if command:
                        gui_queue.put({"type": "chat", "text": f"🗣️ You: {command}"})
                        gui_queue.put({"type": "status", "text": "🧠 Thinking..."})
                        reply = self.query_ollama(command)
                        gui_queue.put({"type": "chat", "text": f"🤖 DCC: {reply}"})
                        tts_queue.put(reply)
                    else:
                        tts_queue.put("I didn't catch that. Let's try again.")
                    state = "WAIT_WAKE"
                    gui_queue.put({"type": "status", "text": "🟢 Listening for wake word..."})

    def clean_command(self, text):
        """Remove any wake‑word fragments from the command."""
        text = text.lower()
        text = re.sub(WAKE_WORDS_PATTERN, "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def query_ollama(self, prompt):
        payload = {
            "model": OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": "You are a helpful, friendly voice assistant named DCC. Answer concisely in a conversational tone."},
                {"role": "user", "content": prompt}
            ],
            "stream": False
        }
        try:
            resp = requests.post(OLLAMA_API_URL, json=payload, timeout=15)
            resp.raise_for_status()
            return resp.json()["message"]["content"]
        except Exception as e:
            return f"Sorry, I'm having trouble thinking. ({e})"

    # ------------------- TTS worker -------------------
    def tts_worker(self):
        while self.running:
            try:
                text = tts_queue.get(timeout=0.5)
                self._speak_windows(text)
            except queue.Empty:
                continue

    def _speak_windows(self, text):
        safe_text = text.replace('"', '`"')
        ps_command = (
            'Add-Type -AssemblyName System.Speech; '
            f'(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak("{safe_text}")'
        )
        try:
            subprocess.run(["powershell", "-Command", ps_command], capture_output=True, timeout=20)
        except Exception as e:
            print(f"TTS error: {e}")

    def stop(self):
        self.running = False
        self.root.destroy()

# ------------------- MAIN -------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = DCCApp(root)
    root.protocol("WM_DELETE_WINDOW", app.stop)
    root.mainloop()