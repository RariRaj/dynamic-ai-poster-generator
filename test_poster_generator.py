import base64
from io import BytesIO
from unittest.mock import patch, Mock

from PIL import Image

from config import INPUT_IMAGE, OUTPUT_DIR, IMAGE_MODEL

from services.image_preprocessing import prepare_reference_image
from services.poster_generator import generate_poster, save_poster

# 1. Prepare the actual reference photograph
reference_image = prepare_reference_image(INPUT_IMAGE)

prompt = "Create an elegant personalized NewYear poster."

# 2. Create a synthetic image for the mocked response
mock_image = Image.new("RGB", (576, 1024), color="darkgreen")

buffer = BytesIO()
mock_image.save(buffer, format="PNG")

mock_bytes = buffer.getvalue()

mock_base64 = base64.b64encode(mock_bytes).decode("utf-8")

# 3. Create a simulated gateway response
mock_response = Mock()

mock_response.status_code = 200
mock_response.ok = True

mock_response.json.return_value = {
    "created": 1234567890,
    "model": IMAGE_MODEL,
    "provider": "cloudflare",
    "data": [{"b64_json": mock_base64}],
}

# 4. Mock requests.post
with patch(
    "services.poster_generator.requests.post", return_value=mock_response
) as mock_post:

    image_bytes = generate_poster(prompt, reference_image)

    # Verify exactly one request
    mock_post.assert_called_once()

    # Inspect the request payload
    payload = mock_post.call_args.kwargs["json"]

    assert payload["prompt"] == prompt
    assert payload["input_image"] == reference_image
    assert payload["model"] == IMAGE_MODEL
    assert payload["size"] == "576x1024"
    assert payload["n"] == 1
    assert payload["response_format"] == "b64_json"

    # Verify response decoding
    assert image_bytes == mock_bytes

    # Save the mocked generated image
    output_path = OUTPUT_DIR / "mock_poster.png"

    save_poster(image_bytes, output_path)

    assert output_path.is_file()

    with Image.open(output_path) as saved_image:
        assert saved_image.size == (576, 1024)
        assert saved_image.format == "PNG"

print("\nPOSTER GENERATION MOCK TEST PASSED")
