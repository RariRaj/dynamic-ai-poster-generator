from PIL import Image
from config import INPUT_IMAGE, OUTPUT_DIR


def check_transparency(path):
    with Image.open(path) as image:

        print("\nImage path:", path)
        print("Image format:", image.format)
        print("Image mode:", image.mode)
        print("Image size:", image.size)

        if "A" not in image.getbands():
            print("No alpha channel found.")
            return

        alpha = image.getchannel("A")

        print("Alpha range:", alpha.getextrema())

        histogram = alpha.histogram()

        total_pixels = image.width * image.height

        transparent = histogram[0]
        opaque = histogram[255]
        semi_transparent = sum(histogram[1:255])

        print("Total pixels:", total_pixels)

        print("Transparent pixels:", transparent, f"({transparent / total_pixels:.2%})")

        print(
            "Semi-transparent pixels:",
            semi_transparent,
            f"({semi_transparent / total_pixels:.2%})",
        )

        print("Opaque pixels:", opaque, f"({opaque / total_pixels:.2%})")


print("----- ORIGINAL INPUT IMAGE -----")

check_transparency(INPUT_IMAGE)

print("\n----- PREPROCESSED IMAGE -----")

check_transparency(OUTPUT_DIR / "reference_preview.png")
