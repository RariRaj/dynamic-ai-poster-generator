import base64

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

from config import MAX_REFERENCE_SIZE

from services.input_validation import validate_image

from services.background_removal import (
    remove_background,
)


def preprocess_image(
    image_path: str | Path,
    auto_remove_background: bool = True,
) -> Image.Image:
    """
    Validate, optionally remove the background,
    and resize the reference image.
    """

    path = validate_image(image_path)

    if path is None:
        raise ValueError("Reference image is required for preprocessing.")

    # Load the photograph
    with Image.open(path) as source:

        image = ImageOps.exif_transpose(source).convert("RGBA")

    print("Original image size:", image.size)

    # Automatically remove background when requested
    if auto_remove_background:

        image = remove_background(image)

    else:

        print("Automatic background removal disabled.")

    # Resize while maintaining aspect ratio
    image.thumbnail(
        (
            MAX_REFERENCE_SIZE,
            MAX_REFERENCE_SIZE,
        ),
        Image.Resampling.LANCZOS,
    )

    # Reject an invisible reference image
    if image.getchannel("A").getextrema()[1] == 0:
        raise ValueError("Reference image is completely transparent.")

    print("Processed image size:", image.size)
    print("Processed image mode:", image.mode)

    print(
        "Alpha range:",
        image.getchannel("A").getextrema(),
    )

    return image


def encode_image(image: Image.Image) -> str:
    """
    Convert the processed image into
    a Base64 PNG data URI.
    """

    buffer = BytesIO()

    image.save(buffer, format="PNG")

    image_bytes = buffer.getvalue()

    encoded = base64.b64encode(image_bytes).decode("utf-8")

    return f"data:image/png;base64,{encoded}"


def prepare_reference_image(
    image_path: str | Path,
    auto_remove_background: bool = True,
) -> str:
    """
    Complete reference image preprocessing pipeline.
    """

    image = preprocess_image(
        image_path=image_path,
        auto_remove_background=auto_remove_background,
    )

    return encode_image(image)
