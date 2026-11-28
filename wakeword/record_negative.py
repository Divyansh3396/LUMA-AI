import sounddevice as sd
import soundfile as sf
import os
import time

OUTPUT_FOLDER = r"D:\NOVA-AI\wakeword\negative"

SAMPLE_RATE = 16000
DURATION = 2.0

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

print("===================================")
print("     NOVA NEGATIVE RECORDER")
print("===================================")

print()
print("This records sounds that are NOT")
print('"Hey NOVA".')
print()
print("Examples:")
print("- Hello")
print("- How are you?")
print("- Open Chrome")
print("- What is the weather?")
print("- Normal conversation")
print("- Silence / room noise")
print()
print("Press Ctrl+C to stop.")
print()

count = 1

try:
    while True:

        input(f"Press ENTER to record negative sample {count}...")

        print()
        print("🎤 Recording...")
        print("Say anything EXCEPT: Hey NOVA")

        audio = sd.rec(
            int(DURATION * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32"
        )

        sd.wait()

        filename = os.path.join(
            OUTPUT_FOLDER,
            f"negative_{count:04d}.wav"
        )

        sf.write(
            filename,
            audio,
            SAMPLE_RATE
        )

        print(f"✅ Saved: {filename}")

        count += 1

        print()
        time.sleep(0.3)

except KeyboardInterrupt:

    print()
    print()
    print("===================================")
    print("Negative recording stopped.")
    print(f"Total samples: {count - 1}")
    print("===================================")
    