import time

from config import (
    INPUT_IMAGE,
    OUTPUT_IMAGE,
    validate_config,
)

from services.image_preprocessing import prepare_reference_image

from services.poster_generator import (
    generate_poster,
    save_poster,
)

PROMPT = """
Create an elegant, premium personalized Happy New Year 2027
greeting poster using the supplied reference photograph.

Reference image:
- Use the person from the supplied reference image.
- Preserve the person's facial features, hairstyle, skin tone,
  expression and natural appearance as closely as possible.
- Maintain the person's original clothing.
- Integrate the person naturally into the New Year design.
- Do not introduce additional people.

Poster design:
- Vertical portrait composition with a 9:16 aspect ratio.
- Luxurious midnight blue, black and metallic gold color palette.
- Elegant decorative golden border.
- Place the person inside a sophisticated golden portrait frame.
- Add spectacular golden fireworks in the background.
- Include sparkling stars, golden confetti, glowing particles
  and elegant festive decorations.
- Create a magical midnight celebration atmosphere.
- Use warm lighting and realistic portrait details.

Typography:
- At the top, write exactly:
  "Happy New Year"

- Below the heading, prominently display:
  "2027"

- Below the portrait, write exactly:
  "May this New Year bring you happiness, success and endless joy."

- At the bottom, write exactly:
  "Warm Wishes from Alex and Family"

Quality requirements:
- Professional luxury greeting card design.
- Elegant and readable golden typography.
- Correct spelling of all requested text.
- Balanced composition with appropriate spacing.
- Realistic facial details.
- High-quality festive decorations.
- No Christmas trees, Santa Claus or Christmas ornaments.
- No additional text, logos or watermarks.
"""


def main():

    start_time = time.perf_counter()

    print("=" * 60)
    print("PERSONALIZED CHRISTMAS POSTER GENERATOR")
    print("=" * 60)

    try:
        # Step 1: Validate configuration
        validate_config()

        print("\nConfiguration validated successfully.")

        # Step 2: Prepare reference image
        print("\nPreparing reference image...")

        reference_image = prepare_reference_image(INPUT_IMAGE)

        print("Reference image prepared successfully.")

        # Step 3: Generate poster
        image_bytes = generate_poster(prompt=PROMPT, reference_image=reference_image)

        # Step 4: Save generated poster
        output_path = save_poster(image_bytes, OUTPUT_IMAGE)

        elapsed_time = time.perf_counter() - start_time

        print("\n" + "=" * 60)
        print("POSTER GENERATED SUCCESSFULLY")
        print("=" * 60)

        print("Output:", output_path)
        print(f"Total execution time: {elapsed_time:.2f} seconds")

    except Exception as error:

        print("\nPoster generation failed.")
        print("Error:", error)

        raise SystemExit(1)


if __name__ == "__main__":
    main()
