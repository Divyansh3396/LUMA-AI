import openwakeword
from openwakeword.model import Model
import sounddevice as sd
import numpy as np


print("===================================")
print("       NOVA WAKE WORD SYSTEM")
print("===================================")

print("Loading wake-word models...")

openwakeword.utils.download_models()

model = Model(
    vad_threshold=0.5
)

print("Wake-word models ready.")
print()

print("Available wake words:")

for name in model.models.keys():
    print(" -", name)

print()
print("🎤 NOVA is listening...")
print("Try saying: Hey Jarvis")
print("Press Ctrl+C to stop.")
print()


SAMPLE_RATE = 16000
CHUNK_SIZE = 1280


try:

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        blocksize=CHUNK_SIZE
    ) as stream:

        while True:

            audio, overflowed = stream.read(
                CHUNK_SIZE
            )

            audio = np.squeeze(audio)

            prediction = model.predict(audio)

            for name, score in prediction.items():

                if score > 0.5:

                    print(
                        f"🔥 DETECTED: {name} "
                        f"| Score: {score:.2f}"
                    )

except KeyboardInterrupt:

    print()
    print("===================================")
    print("NOVA WAKE WORD SYSTEM STOPPED")
    print("===================================")