from pathlib import Path
from time import perf_counter

from config import (
    IMAGE_MODEL,
    OUTPUT_WIDTH,
    OUTPUT_HEIGHT,
)

from services.input_validation import (
    validate_event_details,
    validate_model,
    validate_size,
    validate_image,
)

from services.prompt_builder import build_prompt

from services.image_preprocessing import (
    prepare_reference_image,
)

from services.poster_generator import (
    generate_poster,
    save_poster,
)

from services.output_manager import (
    create_output_path,
)


def create_personalized_poster(
    event_name: str,
    name: str = "",
    date: str = "",
    time: str = "",
    venue: str = "",
    contact: str = "",
    message: str = "",
    theme: str = "",
    style: str = "Elegant",
    additional_instructions: str = "",
    image_path: str | Path | None = None,
    auto_remove_background: bool = True,
    model: str = IMAGE_MODEL,
    width: int = OUTPUT_WIDTH,
    height: int = OUTPUT_HEIGHT,
) -> dict:
    """
    Execute the complete dynamic poster
    generation pipeline.
    """

    start_time = perf_counter()

    print("\nStarting poster generation pipeline...")

    # STEP 1: Validate event details

    details = validate_event_details(
        event_name=event_name,
        name=name,
        date=date,
        time=time,
        venue=venue,
        contact=contact,
        message=message,
        theme=theme,
        style=style,
        additional_instructions=additional_instructions,
    )

    print("Event details validated.")

    # STEP 2: Validate model and dimensions

    model = validate_model(model)

    size = validate_size(f"{width}x{height}")

    print("Model and dimensions validated.")

    # STEP 3: Validate the optional image

    validated_path = validate_image(image_path)

    has_reference_image = validated_path is not None

    # STEP 4: Build the dynamic prompt

    prompt = build_prompt(
        **details,
        has_reference_image=has_reference_image,
    )

    print("Dynamic prompt generated.")

    # STEP 5: Prepare the reference image

    reference_image = None

    if has_reference_image:

        reference_image = prepare_reference_image(
            image_path=validated_path,
            auto_remove_background=auto_remove_background,
        )

        print("Reference image prepared.")

    else:

        print("Text-only poster generation.")

    # STEP 6: Generate the poster

    image_bytes = generate_poster(
        prompt=prompt,
        reference_image=reference_image,
        model=model,
        width=width,
        height=height,
    )

    # STEP 7: Create the unique output path

    output_path = create_output_path(
        event_name=details["event_name"],
        name=details["name"],
    )

    # STEP 8: Save the generated poster

    saved_path = save_poster(
        image_bytes=image_bytes,
        output_path=output_path,
    )

    # STEP 9: Calculate execution time

    elapsed_time = perf_counter() - start_time

    print(f"Pipeline completed in " f"{elapsed_time:.2f} seconds.")

    # STEP 10: Return generation details

    return {
        "status": "success",
        "event_name": details["event_name"],
        "name": details["name"],
        "output_path": str(saved_path),
        "prompt": prompt,
        "requested_model": model,
        "requested_size": size,
        "reference_image_used": has_reference_image,
        "background_removal_requested": (
            has_reference_image and auto_remove_background
        ),
        "elapsed_time": round(elapsed_time, 2),
    }
