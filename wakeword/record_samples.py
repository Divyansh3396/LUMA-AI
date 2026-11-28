import sounddevice as sd
import soundfile as sf
import os
import time


# ==========================================
# SETTINGS
# ==========================================

OUTPUT_FOLDER = r"D:\NOVA-AI\wakeword\positive"

SAMPLE_RATE = 16000
DURATION = 2.0


# ==========================================
# CREATE FOLDER
# ==========================================

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)


print("===================================")
print("      HEY NOVA VOICE RECORDER")
print("===================================")

print()
print("This program will record your")
print('"Hey NOVA" wake-word samples.')
print()
print("Instructions:")
print("1. Press ENTER.")
print("2. Wait for the recording message.")
print("3. Clearly say: Hey NOVA")
print("4. Recording stops automatically.")
print()
print("Press Ctrl+C to stop.")
print()


count = 1


try:

    while True:

        input(
            f"Press ENTER to record sample {count}..."
        )

        print()
        print("🎤 Recording...")
        print("Say: Hey NOVA")

        audio = sd.rec(
            int(
                DURATION *
                SAMPLE_RATE
            ),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32"
        )

        sd.wait()

        filename = os.path.join(
            OUTPUT_FOLDER,
            f"hey_nova_{count:04d}.wav"
        )

        sf.write(
            filename,
            audio,
            SAMPLE_RATE
        )

        print(
            f"✅ Saved: {filename}"
        )

        count += 1

        print()

        time.sleep(0.3)


except KeyboardInterrupt:

    print()
    print()
    print("===================================")
    print("Recording stopped.")
    print(
        f"Total samples created: {count - 1}"
    )
    print("===================================")