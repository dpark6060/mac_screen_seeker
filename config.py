"""Configuration and settings management for Mac Screen Seeker."""

class Config:
    """Application configuration."""

    def __init__(self):
        # Screen region to monitor (x, y, width, height)
        self.monitor_region = None

        # Text to search for
        self.search_text = ""

        # Refresh rate in milliseconds
        self.refresh_rate = 500

        # OCR settings
        self.ocr_language = "eng"
        self.ocr_config = "--psm 11"  # Sparse text - better for screen elements

        # Overlay settings
        self.marker_color = "red"
        self.marker_size = 10
        self.marker_type = "dot"  # "dot" or "rectangle"

        # Running state
        self.is_running = False

    def set_monitor_region(self, x, y, width, height):
        """Set the screen region to monitor."""
        self.monitor_region = {"top": y, "left": x, "width": width, "height": height}

    def set_search_text(self, text):
        """Set the text to search for."""
        self.search_text = text

    def set_refresh_rate(self, rate_ms):
        """Set the refresh rate in milliseconds."""
        self.refresh_rate = max(100, rate_ms)  # Minimum 100ms
