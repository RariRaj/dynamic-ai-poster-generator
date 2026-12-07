def build_prompt(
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
    has_reference_image: bool = True,
) -> str:
    """
    Dynamically construct an image generation prompt
    using user-provided event details.
    """

    # 1. Validate the required input
    event_name = event_name.strip()

    if not event_name:
        raise ValueError("Event name cannot be empty.")

    # 2. Collect the event information
    event_details = {
        "Event heading": event_name,
        "Name": name,
        "Date": date,
        "Time": time,
        "Venue": venue,
        "Contact": contact,
        "Message": message,
    }

    # 3. Include only non-empty fields
    text_lines = []

    for label, value in event_details.items():

        if value.strip():
            text_lines.append(f'- {label}: "{value.strip()}"')

    # 4. Combine event details
    poster_text = "\n".join(text_lines)

    # 5. Construct the reference image instructions
    if has_reference_image:

        image_instructions = """
        Use the supplied reference photograph.
        Preserve the person's facial features,
        hairstyle, expression and natural appearance
        as closely as possible.

        Integrate the person naturally into the design.
        Do not introduce additional people.
        """

    else:

        image_instructions = """
        Create an event-based poster without
        requiring a reference photograph.
        """

    # 6. Set default design preferences
    selected_style = style.strip() or "Elegant"

    selected_theme = theme.strip() or "Choose colors appropriate for the event"

    # 7. Construct the final dynamic prompt
    prompt = f"""
Create a professional personalized poster
for the event "{event_name}".

REFERENCE IMAGE INSTRUCTIONS:
{image_instructions}

DESIGN REQUIREMENTS:
- Design style: {selected_style}
- Color theme: {selected_theme}
- Use decorations appropriate for the event.
- Create a balanced and professional composition.
- Use clear and readable typography.

TEXT TO DISPLAY:
{poster_text}

ADDITIONAL INSTRUCTIONS:
{additional_instructions.strip() or "None"}

QUALITY REQUIREMENTS:
- Render all supplied text accurately.
- Preserve correct spelling, dates and numbers.
- Do not invent missing event information.
- Do not display field labels unless requested.
- Do not add unwanted text, logos or watermarks.
- Maintain appropriate spacing between elements.
- Produce a high-quality professional poster.
"""

    return prompt.strip()
