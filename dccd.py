#!/usr/bin/env python3
"""
dcc - Voice chatbot triggered by multiple wake words / phrases
Uses Vosk (speech-to-text), Ollama (LLM), Windows built‑in TTS.
"""

import json
import queue
import re
import time
import sys
import subprocess

import numpy as np
import sounddevice as sd
import vosk
import requests

# ================= CONFIGURATION =================
VOSK_MODEL_PATH = "vosk-model-small-en-us-0.15"
OLLAMA_API_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"
COMMAND_TIMEOUT = 8   # seconds to wait for a command after wake

# All wake triggers (case‑insensitive):
WAKE_PATTERNS = [
    r"\bhe\b",                       # single word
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

# Combine into one giant pattern (each part is a group)
WAKE_WORDS_PATTERN = "|".join(f"({p})" for p in WAKE_PATTERNS)

# =================================================

def speak(text: str):
    """
    Speak the text using Windows built‑in SAPI voice (offline, always works).
    Also prints the text.
    """
    print(f"🤖 DCC: {text}")
    # Escape double quotes for PowerShell
    safe_text = text.replace('"', '`"')
    ps_command = (
        'Add-Type -AssemblyName System.Speech; '
        '(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak("{0}")'.format(safe_text)
    )
    try:
        subprocess.run(["powershell", "-Command", ps_command], capture_output=True, timeout=15)
    except Exception as e:
        print(f"⚠️ Speech error: {e}")

def query_ollama(prompt: str) -> str:
    """Send prompt to local Ollama LLM and return the assistant's reply."""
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
        print(f"⚠️ Ollama error: {e}")
        return "Sorry, I'm having trouble thinking right now."

def listen_for_wake_word(model, samplerate=16000):
    """
    Listen continuously until any wake pattern is detected.
    Checks both partial and final speech results.
    """
    q = queue.Queue()

    def audio_callback(indata, frames, time, status):
        q.put(bytes(indata))

    rec = vosk.KaldiRecognizer(model, samplerate)
    rec.SetWords(False)

    with sd.InputStream(samplerate=samplerate, blocksize=8000,
                        dtype='int16', channels=1, callback=audio_callback):
        print("🟢 Listening for wake word/phrase ...")
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                # Final result (finished phrase)
                result = json.loads(rec.Result())
                text = result.get("text", "").lower()
                if text:
                    print(f"🎤 (Final)  : {text}")
                if re.search(WAKE_WORDS_PATTERN, text, re.IGNORECASE):
                    return True
            else:
                # Partial result (still speaking)
                partial = json.loads(rec.PartialResult())
                text = partial.get("partial", "").lower()
                if text:
                    print(f"🎤 (Partial): {text}", end="\r")
                if re.search(WAKE_WORDS_PATTERN, text, re.IGNORECASE):
                    return True

def get_command(model, samplerate=16000, timeout=COMMAND_TIMEOUT):
    """
    Capture one user command after the wake word.
    Returns the transcribed text (with wake word removed if repeated).
    """
    q = queue.Queue()

    def audio_callback(indata, frames, time, status):
        q.put(bytes(indata))

    rec = vosk.KaldiRecognizer(model, samplerate)
    rec.SetWords(False)

    speak("Yes? I'm listening.")
    print("🎤 Speak your command...")

    start_time = time.time()
    with sd.InputStream(samplerate=samplerate, blocksize=8000,
                        dtype='int16', channels=1, callback=audio_callback):
        while (time.time() - start_time) < timeout:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                text = result.get("text", "").strip()
                return clean_command(text)
        # Timeout – return whatever we have
        result = json.loads(rec.FinalResult())
        return clean_command(result.get("text", ""))

def clean_command(text: str) -> str:
    """Remove all wake‑word/phrase occurrences from the command."""
    text = text.lower()
    # Remove any match of the wake patterns (with case‑insensitive flag)
    text = re.sub(WAKE_WORDS_PATTERN, "", text, flags=re.IGNORECASE)
    # Collapse multiple spaces and strip
    text = re.sub(r"\s+", " ", text).strip()
    return text

def main():
    print("⏳ Loading speech recognition model...")
    model = vosk.Model(VOSK_MODEL_PATH)
    print("✅ Vosk model loaded.")

    # Check Ollama
    try:
        requests.get("http://localhost:11434/api/tags", timeout=3)
    except Exception:
        print("❌ Ollama is not running. Please start it (`ollama serve`) and try again.")
        sys.exit(1)

    speak("Hello! I am DCC. You can wake me by saying something like 'd c c'. Try it!")
    print("🔁 Ready. Waiting for wake word...")

    while True:
        if listen_for_wake_word(model):
            command = get_command(model)
            if not command:
                speak("I didn't catch that. Let's try again.")
                continue

            print(f"\n🗣️  Heard: {command}")
            print("🧠 Thinking...")
            reply = query_ollama(command)
            speak(reply)
            print("\n--- Waiting for next wake word ---\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)