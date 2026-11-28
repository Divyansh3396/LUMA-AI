import time
import requests
import numpy as np
import sounddevice as sd

from openwakeword.model import Model
from faster_whisper import WhisperModel


# ==========================================
# NOVA SETTINGS
# ==========================================

SAMPLE_RATE = 16000
WAKE_CHUNK = 1280
WAKE_THRESHOLD = 0.70

BACKEND = "http://127.0.0.1:8000"

print("==========================================")
print("             NOVA VOICE SYSTEM")
print("==========================================")


# ==========================================
# LOAD WAKE WORD
# ==========================================

print("Loading wake-word model...")

wake_model = Model(
    wakeword_models=["weather"]
)

print("Wake-word model ready.")


# ==========================================
# LOAD WHISPER
# ==========================================

print("Loading Whisper...")

whisper_model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("Whisper ready.")


# ==========================================
# WAKE WORD
# ==========================================

def wait_for_wake_word():

    print()
    print("🟢 NOVA is waiting for wake word...")

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=WAKE_CHUNK
    ) as stream:

        while True:

            audio, overflowed = stream.read(WAKE_CHUNK)

            if overflowed:
                continue

            audio = np.squeeze(audio)

            prediction = wake_model.predict(audio)

            score = prediction.get("weather", 0)

            if score >= WAKE_THRESHOLD:

                print()
                print("==========================================")
                print("🟢 NOVA ACTIVATED")
                print("Score:", round(score, 3))
                print("==========================================")

                return


# ==========================================
# RECORD COMMAND
# ==========================================

def record_command():

    duration = 5

    print()
    print("🎤 Speak your command now...")
    print(f"Recording for {duration} seconds...")

    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    return np.squeeze(audio)


# ==========================================
# SPEECH TO TEXT
# ==========================================

def transcribe(audio):

    print()
    print("🧠 NOVA is understanding...")

    segments, info = whisper_model.transcribe(
        audio,
        beam_size=5,
        vad_filter=True
    )

    text = ""

    for segment in segments:
        text += segment.text

    return text.strip()


# ==========================================
# SEND TO NOVA
# ==========================================

def ask_nova(text):

    print()
    print("YOU:", text)
    print()
    print("🧠 NOVA is thinking...")

    try:

        response = requests.post(
            f"{BACKEND}/chat",
            json={
                "message": text
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        return data.get(
            "response",
            "NOVA did not return a response."
        )

    except Exception as error:

        return f"NOVA backend error: {error}"


# ==========================================
# MAIN LOOP
# ==========================================

while True:

    try:

        # Wait for wake word
        wait_for_wake_word()

        # Record command
        audio = record_command()

        # Convert speech to text
        text = transcribe(audio)

        if not text:

            print("❌ No speech detected.")
            continue

        # Ask NOVA
        response = ask_nova(text)

        print()
        print("==========================================")
        print("🤖 NOVA:")
        print(response)
        print("==========================================")

        print()
        print("Returning to wake-word mode...")

        time.sleep(1)

    except KeyboardInterrupt:

        print()
        print("NOVA voice system stopped.")
        break

    except Exception as error:

        print()
        print("ERROR:", error)
        time.sleep(2)