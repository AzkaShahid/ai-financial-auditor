from io import BytesIO
from pathlib import Path
import shutil

import cv2
import numpy as np
import pytesseract

from PIL import Image

from config import (
    TESSERACT_PATH,
    OCR_LANGUAGE,
    OCR_TIMEOUT
)


def configure_tesseract():

    if Path(TESSERACT_PATH).is_file():

        pytesseract.pytesseract.tesseract_cmd = (
            TESSERACT_PATH
        )

    elif shutil.which("tesseract"):

        pytesseract.pytesseract.tesseract_cmd = (
            shutil.which("tesseract")
        )

    else:

        raise RuntimeError(
            "Tesseract OCR is not installed or configured."
        )


def preprocess_image(image_bytes):

    image = Image.open(
        BytesIO(image_bytes)
    ).convert("RGB")

    image_array = np.array(image)

    grayscale = cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2GRAY
    )

    denoised = cv2.medianBlur(grayscale, 3)

    _, binary = cv2.threshold(
        denoised,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    return binary


def extract_text_with_ocr(image_bytes):

    configure_tesseract()

    processed_image = preprocess_image(image_bytes)

    ocr_config = "--oem 3 --psm 3"

    text = pytesseract.image_to_string(
        processed_image,
        lang=OCR_LANGUAGE,
        config=ocr_config,
        timeout=OCR_TIMEOUT
    )

    return text.strip()