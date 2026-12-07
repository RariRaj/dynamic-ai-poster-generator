from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from services.input_validation import (
    validate_event_details,
    validate_model,
    validate_size,
    validate_image,
)


# Helper function for testing invalid inputs
def expect_error(function, error_type, *args):

    try:
        function(*args)

    except error_type as error:
        print("Expected error:", error)

    else:
        raise AssertionError("Expected error was not raised.")


# Test 1: Valid event information
details = validate_event_details(
    event_name="  International Yoga Day  ",
    name="  Alex  ",
    date="21 June 2027",
    time="7:00 AM to 8:30 AM",
)

assert details["event_name"] == "International Yoga Day"
assert details["name"] == "Alex"

print("TEST 1 PASSED: Input normalization")


# Test 2: Empty event name
expect_error(
    validate_event_details,
    ValueError,
    " ",
)

print("TEST 2 PASSED: Required field validation")


# Test 3: Optional fields
details = validate_event_details(event_name="Happy New Year")

assert details["venue"] == ""
assert details["time"] == ""
assert details["contact"] == ""

print("TEST 3 PASSED: Optional fields")


# Test 4: Character limit
expect_error(
    validate_event_details,
    ValueError,
    "A" * 101,
)

print("TEST 4 PASSED: Character limit")


# Test 5: Supported model
model = validate_model("@cf/black-forest-labs/flux-2-klein-4b")

assert model == "@cf/black-forest-labs/flux-2-klein-4b"

print("TEST 5 PASSED: Supported model")


# Test 6: Unsupported model
expect_error(
    validate_model,
    ValueError,
    "unknown-model",
)

print("TEST 6 PASSED: Unsupported model")


# Test 7: Valid poster size
assert validate_size("576x1024") == "576x1024"

print("TEST 7 PASSED: Valid poster size")


# Test 8: Invalid poster size
expect_error(
    validate_size,
    ValueError,
    "99999x99999",
)

print("TEST 8 PASSED: Invalid poster size")


# Create temporary files for image testing
with TemporaryDirectory() as temp_dir:

    folder = Path(temp_dir)

    # Test 9: Valid image
    valid_path = folder / "valid_image.png"

    Image.new("RGB", (100, 100), "blue").save(valid_path)

    assert validate_image(valid_path) == valid_path

    print("TEST 9 PASSED: Valid image")

    # Test 10: Missing image
    expect_error(
        validate_image,
        FileNotFoundError,
        folder / "missing.png",
    )

    print("TEST 10 PASSED: Missing image")

    # Test 11: Corrupted image
    invalid_path = folder / "invalid.png"

    invalid_path.write_text("This is not an image.")

    expect_error(
        validate_image,
        ValueError,
        invalid_path,
    )

    print("TEST 11 PASSED: Invalid image")

    # Test 12: Unsupported image format
    gif_path = folder / "sample.gif"

    Image.new("RGB", (100, 100), "green").save(gif_path)

    expect_error(
        validate_image,
        ValueError,
        gif_path,
    )

    print("TEST 12 PASSED: Unsupported format")


# Test 13: No reference image
assert validate_image(None) is None

print("TEST 13 PASSED: Optional reference image")


print("\n" + "=" * 60)
print("ALL 13 INPUT VALIDATION TESTS PASSED")
print("=" * 60)
