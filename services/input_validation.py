from pathlib import Path

from PIL import Image

# Models supported by our enhanced gateway
SUPPORTED_MODELS = {
    "@cf/black-forest-labs/flux-2-klein-4b",
    "@cf/black-forest-labs/flux-2-klein-9b",
    "@cf/black-forest-labs/flux-2-dev",
    "auto",
}


# Supported poster sizes for our initial application
SUPPORTED_SIZES = {
    "576x1024",
    "1024x1024",
    "1024x576",
}


SUPPORTED_IMAGE_FORMATS = {
    "PNG",
    "JPEG",
    "WEBP",
}


MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_DIMENSION = 4096


def validate_event_details(
    event_name: str,
    name: str = "",
    date: str = "",
    time: str = "",
    venue: str = "",
    contact: str = "",
    message: str = "",
    theme: str = "",
    style: str = "",
    additional_instructions: str = "",
) -> dict:

    # Collect user inputs
    details = {
        "event_name": event_name,
        "name": name,
        "date": date,
        "time": time,
        "venue": venue,
        "contact": contact,
        "message": message,
        "theme": theme,
        "style": style,
        "additional_instructions": additional_instructions,
    }

    # Remove unnecessary whitespace
    cleaned_details = {key: (value or "").strip() for key, value in details.items()}

    # Validate mandatory event name
    if not cleaned_details["event_name"]:
        raise ValueError("Event name is required.")

    # Define maximum character limits
    limits = {
        "event_name": 100,
        "name": 100,
        "date": 100,
        "time": 100,
        "venue": 200,
        "contact": 100,
        "message": 500,
        "theme": 200,
        "style": 100,
        "additional_instructions": 1000,
    }

    for field, max_length in limits.items():

        if len(cleaned_details[field]) > max_length:

            raise ValueError(f"{field} must not exceed " f"{max_length} characters.")

    return cleaned_details


def validate_model(model: str) -> str:

    model = model.strip()

    if model not in SUPPORTED_MODELS:
        raise ValueError(f"Unsupported image model: {model}")

    return model


def validate_size(size: str) -> str:

    size = size.strip().lower()

    if size not in SUPPORTED_SIZES:
        raise ValueError(f"Unsupported poster size: {size}")

    return size


def validate_image(image_path: str | Path | None) -> Path | None:

    # Reference image is optional
    if image_path is None or not str(image_path).strip():
        return None

    path = Path(image_path)

    # Check whether the file exists
    if not path.is_file():
        raise FileNotFoundError(f"Reference image not found: {path}")

    # Check file size
    if path.stat().st_size > MAX_IMAGE_BYTES:
        raise ValueError("Reference image must not exceed 10 MB.")

    # Validate actual image content
    try:

        with Image.open(path) as image:

            if image.format not in SUPPORTED_IMAGE_FORMATS:
                raise ValueError(f"Unsupported image format: {image.format}")

            if getattr(image, "is_animated", False):
                raise ValueError("Animated images are not supported.")

            width, height = image.size

            if max(width, height) > MAX_IMAGE_DIMENSION:
                raise ValueError(
                    "Image dimensions must not exceed " "4096 x 4096 pixels."
                )

            image.verify()

        # Reopen and decode the image
        with Image.open(path) as image:
            image.load()

    except (OSError, SyntaxError) as error:

        raise ValueError("The reference image is invalid or corrupted.") from error

    return path
