"""Screen capture functionality using mss library."""

import mss
from PIL import Image


class ScreenCapture:
    """Handles screen capture operations."""

    def __init__(self):
        self.sct = mss.mss()

    def capture_region(self, region):
        """
        Capture a specific screen region.

        Args:
            region: Dictionary with keys 'top', 'left', 'width', 'height'

        Returns:
            PIL Image object of the captured region
        """
        if not region:
            raise ValueError("No region specified for capture")

        # mss capture
        screenshot = self.sct.grab(region)

        # Convert to PIL Image
        img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)

        return img

    def get_screen_size(self):
        """Get the dimensions of the primary monitor."""
        monitor = self.sct.monitors[1]  # Primary monitor
        return monitor["width"], monitor["height"]

    def close(self):
        """Clean up resources."""
        self.sct.close()
