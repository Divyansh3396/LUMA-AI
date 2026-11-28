import requests
import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel


# ==========================================
# WHISPER
# ==========================================

print("Loading NOVA voice model...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("NOVA voice model ready.")


# ==========================================
# LISTEN
# ==========================================

def listen():

    sample_rate = 16000
    duration = 5

    print("\n🎤 NOVA is listening...")

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    audio = np.squeeze(audio)

    print("Processing speech...")

    segments, info = model.transcribe(
        audio,
        beam_size=5
    )

    text = ""

    for segment in segments:
        text += segment.text

    return text.strip()


# ==========================================
# SEND TO NOVA
# ==========================================

def ask_nova(text):

    try:

        response = requests.post(
            "http://127.0.0.1:8000/chat",
            json={
                "message": text
            },
            timeout=120
        )

        data = response.json()

        return data.get(
            "response",
            "NOVA did not return a response."
        )

    except Exception as e:

        return f"NOVA backend connection error: {e}"


# ==========================================
# MAIN LOOP
# ==========================================

while True:

    text = listen()

    if not text:
        print("No speech detected.")
        continue

    print(f"\nYOU: {text}")

    if text.lower() in [
        "quit",
        "exit",
        "stop nova",
        "shutdown nova"
    ]:
        print("NOVA voice system stopped.")
        break

    print("\nNOVA is thinking...")

    response = ask_nova(text)

    print(f"\nNOVA: {response}")

    print("\nPress ENTER to speak again or type q to quit.")

    command = input("> ")

    if command.lower() == "q":
        break