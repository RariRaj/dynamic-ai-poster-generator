import platform
import traceback

import mediapipe as mp
import numpy as np


def check_mediapipe():

    print("Operating system:", platform.system())
    print("Python version:", platform.python_version())
    print("MediaPipe version:", mp.__version__)
    print("NumPy version:", np.__version__)

    # Create a small dummy RGB image
    image_array = np.zeros(
        (64, 64, 3),
        dtype=np.uint8,
    )

    print("Image shape:", image_array.shape)
    print("Image dtype:", image_array.dtype)

    try:

        print("Initializing MediaPipe image...")

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=image_array,
        )

        print("MediaPipe image initialized successfully.")
        print("Image width:", mp_image.width)
        print("Image height:", mp_image.height)

    except Exception:

        print("MediaPipe initialization failed.")
        traceback.print_exc()
        raise


if __name__ == "__main__":
    check_mediapipe()
