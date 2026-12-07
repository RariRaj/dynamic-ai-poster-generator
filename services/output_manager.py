import re

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from config import OUTPUT_DIR


def sanitize_filename(value: str) -> str:
    """
    Convert user-provided text into
    a filename-safe string.
    """

    value = value.strip().lower()

    value = re.sub(
        r"[^a-z0-9]+",
        "_",
        value,
    )

    value = value.strip("_")

    return value[:50].strip("_")


def create_output_path(
    event_name: str,
    name: str = "",
) -> Path:
    """
    Generate a unique output path for a poster.
    """

    event_part = sanitize_filename(event_name) or "poster"

    name_part = sanitize_filename(name)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    unique_id = uuid4().hex[:8]

    filename_parts = [
        event_part,
        name_part,
        timestamp,
        unique_id,
    ]

    filename = "_".join(part for part in filename_parts if part)

    filename += ".png"

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    return OUTPUT_DIR / filename
