"""OCR functionality using Tesseract."""

import pytesseract
from PIL import Image


class OCREngine:
    """Handles OCR text detection."""

    def __init__(self, language="eng", config="--psm 6"):
        """
        Initialize OCR engine.

        Args:
            language: Tesseract language code
            config: Tesseract configuration string
        """
        self.language = language
        self.config = config

    def extract_text_with_boxes(self, image):
        """
        Extract text and bounding boxes from an image.

        Args:
            image: PIL Image object

        Returns:
            List of dictionaries with keys:
                - 'text': detected text
                - 'x': x coordinate
                - 'y': y coordinate
                - 'width': bounding box width
                - 'height': bounding box height
        """
        # Get detailed data from Tesseract
        data = pytesseract.image_to_data(
            image,
            lang=self.language,
            config=self.config,
            output_type=pytesseract.Output.DICT
        )

        results = []
        n_boxes = len(data['text'])

        for i in range(n_boxes):
            text = data['text'][i].strip()

            # Skip empty or whitespace-only text
            if not text:
                continue

            # Get confidence level (filter out low confidence)
            conf = int(data['conf'][i])
            if conf < 20:  # Skip low confidence detections (lowered for screen text)
                continue

            results.append({
                'text': text,
                'x': data['left'][i],
                'y': data['top'][i],
                'width': data['width'][i],
                'height': data['height'][i]
            })

        return results

    def extract_text_only(self, image):
        """
        Extract only text from an image (no coordinates).

        Args:
            image: PIL Image object

        Returns:
            String containing all detected text
        """
        text = pytesseract.image_to_string(
            image,
            lang=self.language,
            config=self.config
        )
        return text.strip()
