import base64
from unittest.mock import Mock, patch

import pytest

from services.poster_generator import (
    generate_poster,
    ContentSafetyError,
)


@pytest.fixture(autouse=True)
def configure_test_gateway(monkeypatch):
    monkeypatch.setattr(
        "services.poster_generator.GATEWAY_API_KEY",
        "dummy_test_key",
    )


# Test 1: Empty prompt validation
def test_empty_prompt():

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        generate_poster(prompt="   ")


# Test 2: Successful image generation
@patch("services.poster_generator.requests.post")
def test_successful_generation(mock_post):

    expected_bytes = b"mock_image_data"

    response = Mock()
    response.ok = True
    response.status_code = 200

    response.json.return_value = {
        "data": [{"b64_json": base64.b64encode(expected_bytes).decode("utf-8")}],
        "provider": "cloudflare",
        "model": "@cf/black-forest-labs/flux-2-klein-4b",
    }

    mock_post.return_value = response

    result = generate_poster(prompt="Create a nature poster.")

    assert result == expected_bytes

    mock_post.assert_called_once()


# Test 3: Content-safety rejection
@patch("services.poster_generator.requests.post")
def test_content_safety_error(mock_post):

    response = Mock()
    response.ok = False
    response.status_code = 400

    response.json.return_value = {
        "error": {
            "type": "invalid_request_error",
            "message": "Your output has been flagged.",
        }
    }

    response.text = "Your output has been flagged."

    mock_post.return_value = response

    with pytest.raises(ContentSafetyError):
        generate_poster(prompt="Create a sample poster.")

    mock_post.assert_called_once()


# Test 4: Authentication failure
@patch("services.poster_generator.requests.post")
def test_authentication_failure(mock_post):

    response = Mock()
    response.ok = False
    response.status_code = 401

    response.json.return_value = {
        "error": {
            "message": "Invalid API key.",
            "type": "authentication_error",
        }
    }

    response.text = "Invalid API key."

    mock_post.return_value = response

    with pytest.raises(RuntimeError, match="401"):
        generate_poster(prompt="Create a nature poster.")


# Test 5: Invalid reference image format
@patch("services.poster_generator.requests.post")
def test_invalid_reference_image(mock_post):

    with pytest.raises(
        ValueError,
        match="Reference image must be a PNG data URI",
    ):
        generate_poster(
            prompt="Create a poster.",
            reference_image="invalid_image",
        )

    mock_post.assert_not_called()


# Test 6: Invalid gateway response
@patch("services.poster_generator.requests.post")
def test_invalid_gateway_response(mock_post):

    response = Mock()
    response.ok = True
    response.status_code = 200
    response.json.return_value = {"data": []}

    mock_post.return_value = response

    with pytest.raises(
        RuntimeError,
        match="Invalid image generation response",
    ):
        generate_poster(prompt="Create a nature poster.")
