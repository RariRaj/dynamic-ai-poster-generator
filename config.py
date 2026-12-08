import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Gateway configuration
GATEWAY_BASE_URL = os.getenv("GATEWAY_BASE_URL", "http://127.0.0.1:3001/v1").rstrip("/")

GATEWAY_API_KEY = os.getenv("GATEWAY_API_KEY", "")

# Image model
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "@cf/black-forest-labs/flux-2-klein-4b")

# Image configuration
OUTPUT_WIDTH = int(os.getenv("OUTPUT_WIDTH", "576"))
OUTPUT_HEIGHT = int(os.getenv("OUTPUT_HEIGHT", "1024"))
MAX_REFERENCE_SIZE = int(os.getenv("MAX_REFERENCE_SIZE", "511"))

REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "180"))

# Input and output directories
INPUT_DIR = BASE_DIR / "inputs"
OUTPUT_DIR = BASE_DIR / "outputs"

INPUT_IMAGE = INPUT_DIR / "person_no_bg.png"
OUTPUT_IMAGE = OUTPUT_DIR / "new_year_poster_2027.png"

# Create directories if they do not exist
INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def validate_config():
    if not GATEWAY_API_KEY or GATEWAY_API_KEY == "your_unified_api_key_here":
        raise ValueError("Gateway API key is missing or not configured.")

    if not INPUT_IMAGE.is_file():
        raise FileNotFoundError(f"Input image not found: {INPUT_IMAGE}")

    if OUTPUT_WIDTH <= 0 or OUTPUT_HEIGHT <= 0:
        raise ValueError("Output dimensions must be positive.")

    if not 1 <= MAX_REFERENCE_SIZE <= 511:
        raise ValueError("Reference image size must be between 1 and 511.")

    if REQUEST_TIMEOUT <= 0:
        raise ValueError("Request timeout must be positive.")


# Background removal configuration
MODEL_DIR = BASE_DIR / "models"

SEGMENTATION_MODEL_PATH = MODEL_DIR / "selfie_segmenter.tflite"

SEGMENTATION_THRESHOLD = 0.5
# Gradio deployment configuration

APP_HOST = os.getenv("APP_HOST", "127.0.0.1")

APP_PORT = int(os.getenv("PORT", "7860"))

APP_ENV = os.getenv("APP_ENV", "development")

IS_PRODUCTION = APP_ENV == "production"

APP_USERNAME = os.getenv("APP_USERNAME", "")

APP_PASSWORD = os.getenv("APP_PASSWORD", "")


def get_app_auth():
    """Configure authentication for the Gradio application."""

    if APP_USERNAME and APP_PASSWORD:
        return (APP_USERNAME, APP_PASSWORD)

    if IS_PRODUCTION:
        raise RuntimeError(
            "APP_USERNAME and APP_PASSWORD are required " "in production."
        )

    return None
