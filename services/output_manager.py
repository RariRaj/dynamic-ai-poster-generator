import re

from datetime import datetime
from pathlib import Path
from uuid import uuid4

from config import OUTPUT_DIR
import time

from config import IS_PRODUCTION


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


def cleanup_old_posters(max_age_seconds: int = 3600):
    """
    Remove generated posters older than the retention period.
    """

    if not OUTPUT_DIR.exists():
        return

    cutoff = time.time() - max_age_seconds

    for file_path in OUTPUT_DIR.glob("*.png"):

        try:
            if file_path.is_symlink():
                continue

            if file_path.is_file() and file_path.stat().st_mtime < cutoff:
                file_path.unlink()

        except OSError:
            print("Unable to clean up an old poster.")


def create_output_path(
    event_name: str,
    name: str = "",
) -> Path:
    """
    Generate a unique output path for a poster.
    """
    if IS_PRODUCTION:
        cleanup_old_posters()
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
