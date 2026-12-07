import base64

from io import BytesIO
from unittest.mock import Mock, patch

from PIL import Image

from services.poster_generator import generate_poster

MODEL_4B = "@cf/black-forest-labs/flux-2-klein-4b"

MODEL_9B = "@cf/black-forest-labs/flux-2-klein-9b"


# Create a synthetic image for testing
buffer = BytesIO()

Image.new(
    "RGB",
    (576, 1024),
    "green",
).save(buffer, format="PNG")

mock_image_bytes = buffer.getvalue()

encoded_image = base64.b64encode(mock_image_bytes).decode("utf-8")

reference_image = f"data:image/png;base64,{encoded_image}"


# Create a simulated successful API response
mock_response = Mock()

mock_response.status_code = 200
mock_response.ok = True

mock_response.json.return_value = {
    "data": [
        {
            "b64_json": encoded_image,
        }
    ],
    "provider": "cloudflare",
    "model": MODEL_4B,
}


with patch(
    "services.poster_generator.GATEWAY_API_KEY",
    "test-key",
), patch(
    "services.poster_generator.requests.post",
    return_value=mock_response,
) as mock_post:

    # Test 1: Dynamic model selection
    result = generate_poster(
        prompt="Create a birthday poster",
        model=MODEL_9B,
    )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["model"] == MODEL_9B
    assert result == mock_image_bytes

    print("\nTEST 1 PASSED: Dynamic model selection")

    # Test 2: Dynamic dimensions
    generate_poster(
        prompt="Create a square poster",
        model=MODEL_4B,
        width=1024,
        height=1024,
    )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["size"] == "1024x1024"

    print("\nTEST 2 PASSED: Dynamic dimensions")

    # Test 3: Reference image included
    generate_poster(
        prompt="Create a personalized poster",
        reference_image=reference_image,
        model=MODEL_4B,
    )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["input_image"] == reference_image

    print("\nTEST 3 PASSED: Reference image included")

    # Test 4: Text-only generation
    generate_poster(
        prompt="Create a festival poster",
        reference_image=None,
        model=MODEL_4B,
    )

    payload = mock_post.call_args.kwargs["json"]

    assert "input_image" not in payload

    print("\nTEST 4 PASSED: Text-only generation")

    # Test 5: Invalid dimensions
    mock_post.reset_mock()

    try:

        generate_poster(
            prompt="Create a poster",
            width=99999,
            height=99999,
        )

    except ValueError:

        mock_post.assert_not_called()

        print("\nTEST 5 PASSED: Invalid dimensions rejected")

    else:

        raise AssertionError("Invalid dimensions were accepted.")

    # Test 6: Unsupported model
    mock_post.reset_mock()

    try:

        generate_poster(
            prompt="Create a poster",
            model="invalid-model",
        )

    except ValueError:

        mock_post.assert_not_called()

        print("\nTEST 6 PASSED: Invalid model rejected")

    else:

        raise AssertionError("Invalid model was accepted.")

    # Test 7: Empty prompt
    mock_post.reset_mock()

    try:

        generate_poster(prompt=" ")

    except ValueError:

        mock_post.assert_not_called()

        print("\nTEST 7 PASSED: Empty prompt rejected")

    else:

        raise AssertionError("Empty prompt was accepted.")

    # Test 8: Automatic model selection
    generate_poster(
        prompt="Create a personalized greeting",
        reference_image=reference_image,
        model="auto",
    )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["model"] == "auto"

    print("\nTEST 8 PASSED: Automatic model selection")


print("\n" + "=" * 60)
print("ALL 8 DYNAMIC POSTER GENERATOR TESTS PASSED")
print("=" * 60)
