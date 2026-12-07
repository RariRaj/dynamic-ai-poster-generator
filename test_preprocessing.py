import base64
from io import BytesIO

from PIL import Image

from config import INPUT_IMAGE, OUTPUT_DIR, MAX_REFERENCE_SIZE, validate_config
from services.image_preprocessing import prepare_reference_image

validate_config()

# Prepare reference image
data_uri = prepare_reference_image(INPUT_IMAGE)

print("\nData URI prefix:", data_uri[:50])
print("Data URI length:", len(data_uri))

# Decode the Base64 data for verification
header, encoded = data_uri.split(",", 1)

image_bytes = base64.b64decode(encoded, validate=True)

print("MIME header:", header)
print("Binary image size:", len(image_bytes), "bytes")

# Reconstruct the image
with Image.open(BytesIO(image_bytes)) as source:
    image = source.copy()

print("Decoded image size:", image.size)
print("Decoded image mode:", image.mode)
print("Decoded image format:", source.format)
print("Alpha channel range:", image.getchannel("A").getextrema())

# Verify the preprocessing requirements
assert header == "data:image/png;base64"
assert image.mode == "RGBA"
assert source.format == "PNG"
assert max(image.size) <= MAX_REFERENCE_SIZE

# Save the decoded image for visual inspection
output_path = OUTPUT_DIR / "reference_preview.png"

image.save(output_path)

print("Preview saved to:", output_path)
print("\nPREPROCESSING TEST PASSED")
