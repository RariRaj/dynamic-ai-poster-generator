import base64

from io import BytesIO
from pathlib import Path

import requests

from PIL import Image

from config import (
    GATEWAY_BASE_URL,
    GATEWAY_API_KEY,
    IMAGE_MODEL,
    OUTPUT_WIDTH,
    OUTPUT_HEIGHT,
    REQUEST_TIMEOUT,
)

from services.input_validation import (
    validate_model,
    validate_size,
)


class ContentSafetyError(RuntimeError):
    """Raised when the AI provider flags generated content."""


def generate_poster(
    prompt: str,
    reference_image: str | None = None,
    model: str = IMAGE_MODEL,
    width: int = OUTPUT_WIDTH,
    height: int = OUTPUT_HEIGHT,
) -> bytes:
    """
    Generate a personalized poster through FreeLLMAPI
    using dynamic model, dimensions and reference image.
    """

    # 1. Validate the prompt
    prompt = prompt.strip()

    if not prompt:
        raise ValueError("Prompt cannot be empty.")

    # 2. Validate the selected model
    model = validate_model(model)

    # 3. Validate poster dimensions
    size = validate_size(f"{width}x{height}")

    # 4. Validate API key
    if not GATEWAY_API_KEY:
        raise ValueError("Gateway API key is missing.")

    # 5. Construct the endpoint
    url = f"{GATEWAY_BASE_URL.rstrip('/')}" "/images/generations"

    # 6. Construct request headers
    headers = {
        "Authorization": f"Bearer {GATEWAY_API_KEY}",
        "Content-Type": "application/json",
    }

    # 7. Construct the dynamic payload
    payload = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "n": 1,
        "response_format": "b64_json",
    }

    # 8. Include reference image only when supplied
    if reference_image is not None:

        if not reference_image.startswith("data:image/png;base64,"):
            raise ValueError("Reference image must be a PNG data URI.")

        payload["input_image"] = reference_image

    print("\nSending image generation request...")
    print("Model:", model)
    print("Poster dimensions:", size)
    print("Gateway endpoint:", url)
    print("Prompt length:", len(prompt))
    print("Reference image length:", len(reference_image or ""))
    print(
        "Reference image:",
        "Included" if reference_image else "Not included",
    )

    # 9. Send the request
    try:

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=REQUEST_TIMEOUT,
        )

    except requests.exceptions.Timeout as error:

        raise RuntimeError("Image generation request timed out.") from error

    except requests.exceptions.ConnectionError as error:

        raise RuntimeError(
            "Unable to connect to FreeLLMAPI. " "Check whether the gateway is running."
        ) from error

    print("HTTP status:", response.status_code)

    # 10. Handle API errors
    if not response.ok:

        error_type = "unknown_error"
        error_message = "Gateway rejected the request."

        try:
            error_data = response.json()
            error_details = error_data.get("error", {})

            if isinstance(error_details, dict):
                error_type = error_details.get("type", "unknown_error")

                error_message = error_details.get("message", error_message)

        except (ValueError, AttributeError):
            pass

        print("\n--- Gateway Error Details ---")
        print("HTTP status:", response.status_code)
        print("Error type:", error_type)
        print("Error message:", str(error_message)[:500])
        print("-----------------------------\n")
        # Handle provider content-safety rejections
        if "output has been flagged" in str(error_message).lower():
            raise ContentSafetyError(
                "The AI provider flagged the generated output "
                "under its content-safety policy."
            )
        raise RuntimeError(
            f"Image generation failed: "
            f"HTTP {response.status_code}\n"
            f"{response.text[:500]}"
        )

    # 11. Extract the generated image
    try:

        result = response.json()

        encoded_image = result["data"][0]["b64_json"]

        image_bytes = base64.b64decode(
            encoded_image,
            validate=True,
        )

        if not image_bytes:
            raise ValueError("Generated image is empty.")

    except (
        KeyError,
        IndexError,
        TypeError,
        ValueError,
    ) as error:

        raise RuntimeError("Invalid image generation response.") from error

    print("Provider:", result.get("provider", "Unknown"))
    print("Returned model:", result.get("model", model))
    print("Generated image bytes:", len(image_bytes))

    return image_bytes


def save_poster(
    image_bytes: bytes,
    output_path: Path,
) -> Path:
    """
    Validate and save the generated poster as PNG.
    """

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with Image.open(BytesIO(image_bytes)) as image:

        image.load()

        print("Generated image format:", image.format)
        print("Generated image size:", image.size)
        print("Generated image mode:", image.mode)

        image.save(
            output_path,
            format="PNG",
        )

    print("Poster saved:", output_path)

    return output_path
