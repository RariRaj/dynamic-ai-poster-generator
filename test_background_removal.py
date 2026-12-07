import base64

from io import BytesIO
from unittest.mock import patch

from PIL import Image

from config import (
    INPUT_DIR,
    OUTPUT_DIR,
    MAX_REFERENCE_SIZE,
)

from services.background_removal import (
    has_transparency,
    remove_background,
)

from services.image_preprocessing import (
    prepare_reference_image,
)

# Test 1: Detect an opaque image

opaque_image = Image.new(
    "RGB",
    (100, 100),
    "blue",
)

assert has_transparency(opaque_image) is False

print("TEST 1 PASSED: Opaque image detected")


# Test 2: Detect a transparent image

transparent_image = Image.new(
    "RGBA",
    (100, 100),
    (255, 0, 0, 128),
)

assert has_transparency(transparent_image) is True

print("TEST 2 PASSED: Transparency detected")


# Test 3: Skip segmentation for transparent image

with patch(
    "services.background_removal.mp.tasks.vision." "ImageSegmenter.create_from_options"
) as mock_segmenter:

    result = remove_background(transparent_image)

    mock_segmenter.assert_not_called()

    assert result.mode == "RGBA"

    assert result.tobytes() == transparent_image.tobytes()

print("TEST 3 PASSED: Unnecessary segmentation skipped")


# Test 4: Real MediaPipe background removal

original_path = INPUT_DIR / "person.jpg"

with Image.open(original_path) as source:

    original = source.convert("RGB")

    result = remove_background(original)

assert result.mode == "RGBA"
assert result.size == original.size

alpha_range = result.getchannel("A").getextrema()

assert alpha_range == (0, 255)

output_path = OUTPUT_DIR / "dynamic_no_bg.png"

result.save(output_path)

print("TEST 4 PASSED: Background removed")
print("Saved:", output_path)


# Test 5: Complete preprocessing pipeline

data_uri = prepare_reference_image(
    original_path,
    auto_remove_background=True,
)

assert data_uri.startswith("data:image/png;base64,")

header, encoded = data_uri.split(",", 1)

image_bytes = base64.b64decode(
    encoded,
    validate=True,
)

with Image.open(BytesIO(image_bytes)) as image:

    assert image.mode == "RGBA"
    assert max(image.size) <= MAX_REFERENCE_SIZE

    assert image.getchannel("A").getextrema()[0] < 255

    image.save(OUTPUT_DIR / "dynamic_reference_preview.png")

print("TEST 5 PASSED: Complete preprocessing pipeline")


# Test 6: Disable background removal

data_uri = prepare_reference_image(
    original_path,
    auto_remove_background=False,
)

_, encoded = data_uri.split(",", 1)

image_bytes = base64.b64decode(
    encoded,
    validate=True,
)

with Image.open(BytesIO(image_bytes)) as image:

    assert image.getchannel("A").getextrema() == (255, 255)

print("TEST 6 PASSED: Background removal disabled")


print("\n" + "=" * 60)
print("ALL 6 BACKGROUND REMOVAL TESTS PASSED")
print("=" * 60)
