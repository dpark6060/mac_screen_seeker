"""Main entry point for Mac Screen Seeker."""

import time
from config import Config
from screen_capture import ScreenCapture
from ocr_engine import OCREngine
from text_matcher import TextMatcher
from overlay import OverlayWindow
from ui_controller import ControlPanel


class MacScreenSeeker:
    """Main application class."""

    def __init__(self):
        """Initialize the application."""
        self.config = Config()
        self.screen_capture = ScreenCapture()
        self.ocr_engine = OCREngine(
            language=self.config.ocr_language,
            config=self.config.ocr_config
        )
        self.text_matcher = TextMatcher(case_sensitive=False)
        self.ui = ControlPanel(
            self.config,
            start_callback=self.start_monitoring,
            stop_callback=self.stop_monitoring
        )
        # Create overlay after UI, passing UI root as parent
        self.overlay = OverlayWindow(self.config, parent=self.ui.root)

        # Hide overlay initially
        self.overlay.hide()

        self.monitoring_active = False
        self.last_update_time = 0

    def start_monitoring(self):
        """Start the monitoring loop."""
        self.monitoring_active = True
        self.overlay.show()
        self.monitor_loop()

    def stop_monitoring(self):
        """Stop the monitoring loop."""
        self.monitoring_active = False
        self.overlay.clear_markers()
        self.overlay.hide()

    def monitor_loop(self):
        """Main monitoring loop."""
        if not self.monitoring_active:
            return

        current_time = time.time() * 1000  # Convert to milliseconds

        # Check if it's time to update
        if current_time - self.last_update_time >= self.config.refresh_rate:
            self.last_update_time = current_time

            try:
                # Capture screen region
                image = self.screen_capture.capture_region(self.config.monitor_region)

                # Perform OCR
                ocr_results = self.ocr_engine.extract_text_with_boxes(image)

                # Debug: Print detected text (first time only)
                if not hasattr(self, '_debug_printed'):
                    print(f"\n[DEBUG] Detected {len(ocr_results)} text elements:")
                    for r in ocr_results[:10]:  # Show first 10
                        print(f"  - '{r['text']}'")
                    if len(ocr_results) > 10:
                        print(f"  ... and {len(ocr_results) - 10} more")
                    self._debug_printed = True

                # Find matches
                matches = self.text_matcher.find_matches(
                    ocr_results,
                    self.config.search_text
                )

                # Debug: Print match count
                if matches:
                    print(f"[DEBUG] Found {len(matches)} matches for '{self.config.search_text}'")

                # Update overlay
                self.overlay.draw_markers(matches)

            except Exception as e:
                print(f"Error during monitoring: {e}")

        # Update overlay and UI
        try:
            self.overlay.update()
            self.ui.update()
        except Exception as e:
            print(f"Error updating UI: {e}")
            return

        # Schedule next iteration
        if self.monitoring_active:
            self.ui.root.after(10, self.monitor_loop)

    def run(self):
        """Run the application."""
        try:
            self.ui.mainloop()
        finally:
            # Cleanup
            self.screen_capture.close()
            try:
                self.overlay.destroy()
            except:
                pass


def main():
    """Entry point."""
    app = MacScreenSeeker()
    app.run()


if __name__ == "__main__":
    main()
