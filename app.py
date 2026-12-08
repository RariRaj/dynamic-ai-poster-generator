import gradio as gr
import traceback
from config import (
    BASE_DIR,
    IMAGE_MODEL,
    OUTPUT_WIDTH,
    OUTPUT_HEIGHT,
)

from services.poster_pipeline import (
    create_personalized_poster,
)

from services.input_validation import (
    validate_event_details,
    validate_image,
    SUPPORTED_MODELS,
    SUPPORTED_SIZES,
)

from services.prompt_builder import build_prompt
from config import (
    APP_HOST,
    APP_PORT,
    IS_PRODUCTION,
    get_app_auth,
)
from services.poster_generator import ContentSafetyError

# Available image models

MODEL_CHOICES = [
    (
        "FLUX.2 Klein 4B",
        "@cf/black-forest-labs/flux-2-klein-4b",
    ),
    (
        "FLUX.2 Klein 9B",
        "@cf/black-forest-labs/flux-2-klein-9b",
    ),
    (
        "FLUX.2 Dev",
        "@cf/black-forest-labs/flux-2-dev",
    ),
    (
        "Automatic Model Selection",
        "auto",
    ),
]


# Available poster dimensions

SIZE_CHOICES = [
    ("Portrait (576 x 1024)", "576x1024"),
    ("Square (1024 x 1024)", "1024x1024"),
    ("Landscape (1024 x 576)", "1024x576"),
]


DEFAULT_MODEL = (
    IMAGE_MODEL
    if IMAGE_MODEL in SUPPORTED_MODELS
    else "@cf/black-forest-labs/flux-2-klein-4b"
)

configured_size = f"{OUTPUT_WIDTH}x{OUTPUT_HEIGHT}"

DEFAULT_SIZE = configured_size if configured_size in SUPPORTED_SIZES else "576x1024"


# Function to preview the dynamic prompt


def preview_prompt(
    event_name,
    name,
    date,
    time,
    venue,
    contact,
    message,
    theme,
    style,
    additional_instructions,
    image_path,
):

    try:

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

        validated_path = validate_image(image_path)

        prompt = build_prompt(
            **details,
            has_reference_image=(validated_path is not None),
        )

        return prompt

    except Exception as error:
        print("\n--- Application Error Traceback ---")
        traceback.print_exc()
        print("-----------------------------------\n")
        return f"Unable to preview prompt: {error}"


# Main poster generation callback


def generate_from_ui(
    event_name,
    name,
    date,
    time,
    venue,
    contact,
    message,
    theme,
    style,
    additional_instructions,
    image_path,
    auto_remove_background,
    model,
    size,
):

    try:

        # Convert selected size into integers

        width, height = map(
            int,
            size.split("x"),
        )

        # Execute existing backend pipeline

        result = create_personalized_poster(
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
            image_path=image_path,
            auto_remove_background=auto_remove_background,
            model=model,
            width=width,
            height=height,
        )

        output_path = result["output_path"]

        # Prepare generation information

        summary = (
            "Poster generated successfully!\n\n"
            f"Event: {result['event_name']}\n"
            f"Name: {result['name'] or 'Not provided'}\n"
            f"Requested model: "
            f"{result['requested_model']}\n"
            f"Requested size: "
            f"{result['requested_size']}\n"
            f"Reference image used: "
            f"{result['reference_image_used']}\n"
            f"Background removal requested: "
            f"{result['background_removal_requested']}\n"
            f"Execution time: "
            f"{result['elapsed_time']} seconds"
        )

        return (
            output_path,
            output_path,
            result["prompt"],
            summary,
        )

    except (ValueError, FileNotFoundError) as error:

        return (
            None,
            None,
            "",
            f"Input error: {error}",
        )

    except RuntimeError as error:

        # Avoid exposing raw provider responses in the UI
        if "HTTP 429" in str(error):
            message = "Rate limit or quota exceeded."
        elif "HTTP 401" in str(error):
            message = "Gateway authentication failed."
        elif "timed out" in str(error):
            message = "Image generation timed out."
        elif "Unable to connect" in str(error):
            message = "FreeLLMAPI is not reachable."
        elif isinstance(error, ContentSafetyError):
            message = (
                "The AI provider flagged the generated output "
                "under its content-safety policy. "
                "Please review your prompt and reference image."
            )
        else:
            message = (
                "Generation failed. Check the local " "application and gateway logs."
            )

        return (
            None,
            None,
            "",
            message,
        )

    except Exception as error:

        return (
            None,
            None,
            "",
            f"Unexpected error: {type(error).__name__}. " "Check the application logs.",
        )


# Build Gradio interface

with gr.Blocks(
    title="AI Personalized Poster Generator",
    delete_cache=(3600, 3600),
) as demo:

    gr.Markdown("""
        # AI Personalized Poster Generator

        Create customized event posters, invitations
        and greetings using AI.

        Enter your event details, optionally upload
        a photograph, and generate your personalized poster.
        """)

    with gr.Row():

        # LEFT COLUMN: User inputs

        with gr.Column(scale=1):

            gr.Markdown("## 1. Reference Photograph")

            reference_image = gr.File(
                label="Upload Reference Photograph (Optional)",
                file_types=[".png", ".jpg", ".jpeg", ".webp"],
                type="filepath",
            )

            auto_remove_background = gr.Checkbox(
                label="Automatically Remove Background",
                value=True,
            )

            gr.Markdown("## 2. Event Information")

            event_name = gr.Textbox(
                label="Event Name *",
                placeholder="International Yoga Day",
            )

            name = gr.Textbox(
                label="Name / Organizer / Trainer",
                placeholder="Trainer: Alex",
            )

            with gr.Row():

                date = gr.Textbox(
                    label="Event Date",
                    placeholder="21 June 2027",
                )

                time = gr.Textbox(
                    label="Event Time",
                    placeholder="7 AM to 8:30 AM",
                )

            venue = gr.Textbox(
                label="Venue",
                placeholder="Green Wellness Studio",
            )

            contact = gr.Textbox(
                label="Contact Information",
                placeholder="Phone number or email",
            )

            message = gr.Textbox(
                label="Greeting / Message",
                placeholder="Breathe, Stretch and Balance",
                lines=3,
            )

            gr.Markdown("## 3. Design Preferences")

            theme = gr.Textbox(
                label="Color Theme",
                placeholder="Natural green and beige",
            )

            style = gr.Dropdown(
                label="Design Style",
                choices=[
                    "Elegant",
                    "Modern",
                    "Minimalist",
                    "Luxury",
                    "Traditional",
                    "Festive",
                    "Professional",
                    "Creative",
                ],
                value="Elegant",
            )

            additional_instructions = gr.Textbox(
                label="Additional Design Instructions",
                placeholder=(
                    "Describe decorations, layout, " "background or typography."
                ),
                lines=3,
            )

            gr.Markdown("## 4. Generation Settings")

            model = gr.Dropdown(
                label="Image Generation Model",
                choices=MODEL_CHOICES,
                value=DEFAULT_MODEL,
            )

            size = gr.Dropdown(
                label="Poster Dimensions",
                choices=SIZE_CHOICES,
                value=DEFAULT_SIZE,
            )

            with gr.Row():

                preview_button = gr.Button("Preview Prompt")

                generate_button = gr.Button(
                    "Generate Poster",
                    variant="primary",
                )

        # RIGHT COLUMN: Results

        with gr.Column(scale=1):

            gr.Markdown("## Generated Poster")

            poster_output = gr.Image(
                label="Poster Preview",
                type="filepath",
                interactive=False,
            )

            download_output = gr.File(
                label="Download Generated Poster",
                interactive=False,
            )

            status_output = gr.Textbox(
                label="Generation Status",
                lines=9,
                interactive=False,
            )

            with gr.Accordion(
                "View Generated Prompt",
                open=False,
            ):

                prompt_output = gr.Textbox(
                    label="Dynamic Prompt",
                    lines=18,
                    interactive=False,
                )

    # Common input components

    prompt_inputs = [
        event_name,
        name,
        date,
        time,
        venue,
        contact,
        message,
        theme,
        style,
        additional_instructions,
        reference_image,
    ]

    # Connect preview button to preview function

    preview_button.click(
        fn=preview_prompt,
        inputs=prompt_inputs,
        outputs=prompt_output,
    )

    # Connect generate button to backend pipeline

    generate_button.click(
        fn=generate_from_ui,
        inputs=prompt_inputs
        + [
            auto_remove_background,
            model,
            size,
        ],
        outputs=[
            poster_output,
            download_output,
            prompt_output,
            status_output,
        ],
        concurrency_limit=1,
    )


# Launch application locally or on Render

if __name__ == "__main__":

    demo.queue(
        max_size=5,
        default_concurrency_limit=1,
    ).launch(
        server_name=APP_HOST,
        server_port=APP_PORT,
        share=False,
        inbrowser=not IS_PRODUCTION,
        auth=get_app_auth(),
        max_file_size="10mb",
        show_error=False,
        blocked_paths=[
            str(BASE_DIR / ".env"),
            str(BASE_DIR / ".git"),
            str(BASE_DIR / ".venv"),
            str(BASE_DIR / "models"),
        ],
    )
