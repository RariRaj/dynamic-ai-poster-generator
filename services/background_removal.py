import mediapipe as mp
import numpy as np

from PIL import Image

from config import (
    SEGMENTATION_MODEL_PATH,
    SEGMENTATION_THRESHOLD,
)


def has_transparency(image: Image.Image) -> bool:
    """
    Check whether an image contains transparent
    or partially transparent pixels.
    """

    rgba_image = image.convert("RGBA")

    alpha = rgba_image.getchannel("A")

    return alpha.getextrema()[0] < 255


def remove_background(
    image: Image.Image,
    threshold: float = SEGMENTATION_THRESHOLD,
) -> Image.Image:
    """
    Remove the background from a portrait
    using MediaPipe Selfie Segmenter.
    """

    if not 0 <= threshold <= 1:
        raise ValueError("Segmentation threshold must be between 0 and 1.")

    # Convert image to RGBA
    image = image.convert("RGBA")

    min_alpha, max_alpha = image.getchannel("A").getextrema()

    if max_alpha == 0:
        raise ValueError("The supplied image is completely transparent.")

    # Skip segmentation if transparency already exists
    if has_transparency(image):

        print("Image already contains transparency.")

        return image

    # Verify that the model exists
    if not SEGMENTATION_MODEL_PATH.is_file():

        raise FileNotFoundError(
            f"Segmentation model not found: " f"{SEGMENTATION_MODEL_PATH}"
        )

    print("Removing image background...")

    # MediaPipe requires an RGB image
    rgb_image = image.convert("RGB")

    # Convert Pillow image to NumPy array
    image_array = np.ascontiguousarray(np.asarray(rgb_image, dtype=np.uint8))

    # Create MediaPipe image
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=image_array,
    )

    # Configure the segmentation model
    options = mp.tasks.vision.ImageSegmenterOptions(
        base_options=mp.tasks.BaseOptions(
            model_asset_path=str(SEGMENTATION_MODEL_PATH)
        ),
        running_mode=(mp.tasks.vision.RunningMode.IMAGE),
        output_category_mask=False,
        output_confidence_masks=True,
    )

    # Perform segmentation
    with mp.tasks.vision.ImageSegmenter.create_from_options(options) as segmenter:

        result = segmenter.segment(mp_image)

        if not result.confidence_masks:
            raise RuntimeError("MediaPipe returned no confidence mask.")

        confidence_mask = result.confidence_masks[0].numpy_view().copy().squeeze()

    # Convert confidence values to an alpha mask
    binary_mask = np.where(
        confidence_mask > threshold,
        255,
        0,
    ).astype(np.uint8)

    alpha = Image.fromarray(binary_mask)

    # Ensure the mask matches the original image dimensions
    if alpha.size != image.size:

        alpha = alpha.resize(
            image.size,
            Image.Resampling.NEAREST,
        )

    # Apply transparency
    output_image = image.copy()

    output_image.putalpha(alpha)

    # Verify segmentation result
    min_alpha, max_alpha = output_image.getchannel("A").getextrema()

    if min_alpha == 255:
        raise RuntimeError("Background removal produced " "a completely opaque image.")

    if max_alpha == 0:
        raise RuntimeError("No foreground person was detected.")

    print("Background removed successfully.")
    print("Alpha range:", (min_alpha, max_alpha))

    return output_image
