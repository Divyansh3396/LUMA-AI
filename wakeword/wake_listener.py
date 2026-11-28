import time
import numpy as np
import sounddevice as sd
from openwakeword.model import Model

SAMPLE_RATE = 16000
CHUNK_SIZE = 1280
THRESHOLD = 0.70

print("======================================")
print("        NOVA WAKE WORD SYSTEM")
print("======================================")
print("Loading Weather wake-word model...")

wake_model = Model(
    wakeword_models=["weather"]
)

print("Wake-word model ready.")
print("Temporary wake word: Weather")
print("Waiting...")


def listen_for_wake_word():

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=CHUNK_SIZE
    ) as stream:

        while True:

            audio, overflowed = stream.read(CHUNK_SIZE)

            if overflowed:
                continue

            audio = np.squeeze(audio)

            predictions = wake_model.predict(audio)

            score = predictions.get("weather", 0)

            if score >= THRESHOLD:

                print()
                print("======================================")
                print("🟢 NOVA ACTIVATED")
                print("Wake word: WEATHER")
                print("Score:", round(score, 3))
                print("======================================")

                return


if __name__ == "__main__":

    try:
        while True:

            listen_for_wake_word()

            print("🎤 NOVA is ready for your command...")

            # Temporary pause.
            # We will replace this with the Whisper command listener next.

            time.sleep(3)

            print("🔄 Returning to wake-word listening...")

    except KeyboardInterrupt:
        print("\nNOVA wake-word listener stopped.")