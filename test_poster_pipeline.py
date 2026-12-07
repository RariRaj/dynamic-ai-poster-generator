import base64

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from PIL import Image

from services.poster_pipeline import (
    create_personalized_poster,
)

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"


# Create a simulated generated poster
buffer = BytesIO()

Image.new(
    "RGB",
    (576, 1024),
    "darkgreen",
).save(buffer, format="PNG")

mock_image_bytes = buffer.getvalue()

encoded_image = base64.b64encode(mock_image_bytes).decode("utf-8")


# Create a simulated API response
mock_response = Mock()

mock_response.status_code = 200
mock_response.ok = True

mock_response.json.return_value = {
    "data": [{"b64_json": encoded_image}],
    "provider": "cloudflare",
    "model": MODEL,
}


# Use temporary files for testing
with TemporaryDirectory() as temp_dir:

    temp_path = Path(temp_dir)

    output_dir = temp_path / "outputs"

    # Create a transparent reference photograph
    reference_path = temp_path / "reference.png"

    reference = Image.new(
        "RGBA",
        (800, 600),
        (0, 0, 0, 0),
    )

    reference.paste(
        (100, 150, 200, 255),
        (200, 100, 600, 500),
    )

    reference.save(reference_path)

    with patch(
        "services.poster_generator.GATEWAY_API_KEY",
        "test-key",
    ), patch(
        "services.output_manager.OUTPUT_DIR",
        output_dir,
    ), patch(
        "services.poster_generator.requests.post",
        return_value=mock_response,
    ) as mock_post:

        # TEST 1: Complete personalized poster pipeline

        result = create_personalized_poster(
            event_name="International Yoga Day",
            name="Trainer: Alex",
            date="21 June 2027",
            time="7:00 AM to 8:30 AM",
            venue="Green Wellness Studio",
            message="Breathe, Stretch and Balance",
            theme="Natural green and beige",
            style="Elegant",
            image_path=reference_path,
            model=MODEL,
            width=576,
            height=1024,
        )

        assert result["status"] == "success"

        assert result["reference_image_used"] is True

        assert Path(result["output_path"]).is_file()

        assert result["requested_size"] == "576x1024"

        payload = mock_post.call_args.kwargs["json"]

        assert "International Yoga Day" in payload["prompt"]
        assert "Trainer: Alex" in payload["prompt"]
        assert "21 June 2027" in payload["prompt"]
        assert "7:00 AM to 8:30 AM" in payload["prompt"]

        assert "input_image" in payload

        print("\nTEST 1 PASSED: Complete poster pipeline")

        # TEST 2: Verify preprocessed reference image

        data_uri = payload["input_image"]

        header, encoded = data_uri.split(",", 1)

        assert header == "data:image/png;base64"

        reference_bytes = base64.b64decode(
            encoded,
            validate=True,
        )

        with Image.open(BytesIO(reference_bytes)) as image:

            assert image.mode == "RGBA"
            assert max(image.size) <= 511
            assert image.getchannel("A").getextrema()[0] < 255

        print("\nTEST 2 PASSED: Reference image verified")

        # TEST 3: Verify saved poster

        with Image.open(result["output_path"]) as poster:

            assert poster.format == "PNG"
            assert poster.size == (576, 1024)

        print("\nTEST 3 PASSED: Saved poster verified")

        # TEST 4: Text-only poster generation

        result_without_image = create_personalized_poster(
            event_name="Happy New Year 2027",
            name="Alex and Family",
            message="Wishing you happiness and success.",
            image_path=None,
            model=MODEL,
        )

        payload = mock_post.call_args.kwargs["json"]

        assert result_without_image["status"] == "success"

        assert result_without_image["reference_image_used"] is False

        assert "input_image" not in payload

        assert Path(result_without_image["output_path"]).is_file()

        print("\nTEST 4 PASSED: Text-only pipeline")

        # TEST 5: Unique output filenames

        poster1 = create_personalized_poster(
            event_name="Birthday",
            name="Alex",
            model=MODEL,
        )

        poster2 = create_personalized_poster(
            event_name="Birthday",
            name="Alex",
            model=MODEL,
        )

        assert poster1["output_path"] != poster2["output_path"]

        assert Path(poster1["output_path"]).is_file()
        assert Path(poster2["output_path"]).is_file()

        print("\nTEST 5 PASSED: Unique poster filenames")

        # TEST 6: Reject empty event name

        mock_post.reset_mock()

        try:

            create_personalized_poster(
                event_name=" ",
                model=MODEL,
            )

        except ValueError:

            mock_post.assert_not_called()

            print("\nTEST 6 PASSED: Invalid event rejected")

        else:

            raise AssertionError("Empty event name was accepted.")

        # TEST 7: Reject missing reference image

        mock_post.reset_mock()

        try:

            create_personalized_poster(
                event_name="Christmas",
                image_path=temp_path / "missing.png",
                model=MODEL,
            )

        except FileNotFoundError:

            mock_post.assert_not_called()

            print("\nTEST 7 PASSED: Missing image rejected")

        else:

            raise AssertionError("Missing image was accepted.")

        # TEST 8: Reject unsupported model

        mock_post.reset_mock()

        try:

            create_personalized_poster(
                event_name="Birthday",
                model="unknown-model",
            )

        except ValueError:

            mock_post.assert_not_called()

            print("\nTEST 8 PASSED: Invalid model rejected")

        else:

            raise AssertionError("Unsupported model was accepted.")

        # TEST 9: Reject invalid dimensions

        mock_post.reset_mock()

        try:

            create_personalized_poster(
                event_name="Birthday",
                model=MODEL,
                width=99999,
                height=99999,
            )

        except ValueError:

            mock_post.assert_not_called()

            print("\nTEST 9 PASSED: Invalid dimensions rejected")

        else:

            raise AssertionError("Invalid dimensions were accepted.")

        # TEST 10: Handle provider quota exhaustion

        failed_response = Mock()

        failed_response.status_code = 429
        failed_response.ok = False

        failed_response.text = "Quota exceeded"

        mock_post.return_value = failed_response

        existing_files = set(output_dir.glob("*.png"))

        try:

            create_personalized_poster(
                event_name="Christmas",
                model=MODEL,
            )

        except RuntimeError as error:

            assert "429" in str(error)

            assert set(output_dir.glob("*.png")) == existing_files

            print("\nTEST 10 PASSED: API error handled")

        else:

            raise AssertionError("API error was not handled.")


print("\n" + "=" * 60)
print("ALL 10 POSTER PIPELINE TESTS PASSED")
print("=" * 60)
