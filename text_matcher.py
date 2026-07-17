"""Text matching and search functionality."""


class TextMatcher:
    """Handles text searching and matching."""

    def __init__(self, case_sensitive=False):
        """
        Initialize text matcher.

        Args:
            case_sensitive: Whether to perform case-sensitive matching
        """
        self.case_sensitive = case_sensitive

    def find_matches(self, ocr_results, search_text):
        """
        Find all occurrences of search_text in OCR results.

        Args:
            ocr_results: List of dicts from OCREngine.extract_text_with_boxes()
            search_text: Text string to search for

        Returns:
            List of dictionaries with match information:
                - 'text': matched text
                - 'x': x coordinate
                - 'y': y coordinate
                - 'width': bounding box width
                - 'height': bounding box height
        """
        if not search_text:
            return []

        matches = []

        # Prepare search text
        search_lower = search_text if self.case_sensitive else search_text.lower()

        for result in ocr_results:
            result_text = result['text']
            result_compare = result_text if self.case_sensitive else result_text.lower()

            # Check for exact match
            if search_lower == result_compare:
                matches.append(result)
            # Check for partial match (search text is within result text)
            elif search_lower in result_compare:
                matches.append(result)

        return matches

    def find_matches_in_full_text(self, ocr_results, search_text):
        """
        Find matches by combining all OCR text and searching across word boundaries.
        Useful for finding phrases that span multiple detected text boxes.

        Args:
            ocr_results: List of dicts from OCREngine.extract_text_with_boxes()
            search_text: Text string to search for

        Returns:
            List of dictionaries with match information
        """
        if not search_text:
            return []

        # Sort results by position (top to bottom, left to right)
        sorted_results = sorted(ocr_results, key=lambda r: (r['y'], r['x']))

        # Build full text with position tracking
        full_text = " ".join([r['text'] for r in sorted_results])

        search_compare = search_text if self.case_sensitive else search_text.lower()
        full_compare = full_text if self.case_sensitive else full_text.lower()

        matches = []

        # Find all occurrences in combined text
        start_pos = 0
        while True:
            pos = full_compare.find(search_compare, start_pos)
            if pos == -1:
                break

            # For phrase matches, return the bounding box of the first word
            # (More sophisticated implementation could merge boxes)
            word_count = 0
            char_count = 0

            for result in sorted_results:
                word_len = len(result['text'])
                if char_count <= pos < char_count + word_len:
                    matches.append(result)
                    break
                char_count += word_len + 1  # +1 for space

            start_pos = pos + 1

        return matches
