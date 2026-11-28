import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel


# Load Whisper model
print("Loading NOVA voice model...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("NOVA voice model ready.")


def listen():

    print("\n🎤 NOVA is listening...")

    sample_rate = 16000
    duration = 5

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


if __name__ == "__main__":

    while True:

        text = listen()

        if text:
            print("You:", text)

        else:
            print("No speech detected.")

        command = input("\nPress ENTER to listen again or type q to quit: ")

        if command.lower() == "q":
            break