import hashlib
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "selfie_segmenter.tflite"

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "image_segmenter/selfie_segmenter/"
    "float16/latest/selfie_segmenter.tflite"
)

EXPECTED_SHA256 = "191ac9529ae506ee0beefa6b2c945a172" "dab9d07d1e802a290a4e4038226658b"


def calculate_checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download_model():

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    if MODEL_PATH.is_file():
        if calculate_checksum(MODEL_PATH) == EXPECTED_SHA256:
            print("MediaPipe model already available and verified.")
            return

        raise RuntimeError("Existing model checksum does not match.")

    temporary_path = MODEL_PATH.with_suffix(".download")

    try:
        print("Downloading MediaPipe selfie segmentation model...")

        with urllib.request.urlopen(
            MODEL_URL,
            timeout=60,
        ) as response:

            temporary_path.write_bytes(response.read())

        if calculate_checksum(temporary_path) != EXPECTED_SHA256:
            raise RuntimeError("Downloaded model checksum mismatch.")

        temporary_path.replace(MODEL_PATH)

        print("MediaPipe model downloaded and verified.")

    finally:
        temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    download_model()
