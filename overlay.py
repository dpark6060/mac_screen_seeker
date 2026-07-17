"""Overlay window for displaying markers on screen."""

import tkinter as tk
from ctypes import c_void_p
from Cocoa import NSApp, NSColor, NSView
import objc


class OverlayWindow:
    """Transparent overlay window for displaying markers."""

    def __init__(self, config, parent=None):
        """
        Initialize overlay window.

        Args:
            config: Config object with overlay settings
            parent: Parent tkinter window (optional)
        """
        self.config = config

        # Use Toplevel instead of Tk since there's already a main window
        if parent:
            self.root = tk.Toplevel(parent)
        else:
            self.root = tk.Tk()

        # Configure window
        self.root.overrideredirect(True)  # Remove window decorations
        self.root.attributes('-topmost', True)  # Always on top

        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Set window to cover entire screen
        self.root.geometry(f"{screen_width}x{screen_height}+0+0")

        # Create canvas for drawing - we'll set transparency via NSWindow
        self.canvas = tk.Canvas(
            self.root,
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Force window update to get the window handle
        self.root.update_idletasks()

        # Make window transparent and click-through using PyObjC
        # This must be done AFTER the window is created but BEFORE showing it
        self._make_transparent_and_clickthrough()

        # Now set the canvas background to empty after NSWindow transparency is set
        self.canvas.configure(bg='')

        self.markers = []

    def _make_transparent_and_clickthrough(self):
        """Make the window transparent and click-through using macOS APIs."""
        try:
            # Force window creation and get its handle
            self.root.update_idletasks()
            self.root.update()

            # Get the window ID from tkinter
            window_id = self.root.winfo_id()

            # Convert window ID to NSView and then get the NSWindow
            # The window ID is actually a pointer to the NSView
            nsview = objc.objc_object(c_void_p=window_id)
            overlay_window = nsview.window()

            if overlay_window is None:
                # Fallback: try to find by searching all windows
                print("Warning: Could not get window directly, searching...")
                windows = NSApp.windows()
                # Try to find our window by checking window titles or levels
                for w in windows:
                    if w.isVisible():
                        overlay_window = w
                        break

            if overlay_window:
                print(f"Found window: {overlay_window}")

                # Make the window background completely transparent
                overlay_window.setOpaque_(False)
                overlay_window.setBackgroundColor_(NSColor.clearColor())

                # Set window transparency/alpha
                overlay_window.setAlphaValue_(1.0)

                # Set it to ignore mouse events (click-through)
                overlay_window.setIgnoresMouseEvents_(True)

                # Set the window level to float above other windows
                # Use CGWindowLevelForKey(kCGOverlayWindowLevel) = 102
                overlay_window.setLevel_(102)

                # Make it non-activating so it doesn't steal focus
                # NSWindowStyleMaskNonactivatingPanel = 1 << 7
                current_style = overlay_window.styleMask()
                overlay_window.setStyleMask_(current_style | (1 << 7))

                # Disable shadow
                overlay_window.setHasShadow_(False)

                print("Transparency settings applied successfully")
            else:
                print("Warning: Could not find NSWindow")

        except Exception as e:
            import traceback
            print(f"Warning: Could not enable transparency/click-through: {e}")
            traceback.print_exc()

    def clear_markers(self):
        """Remove all markers from the overlay."""
        for marker_id in self.markers:
            self.canvas.delete(marker_id)
        self.markers = []

    def draw_markers(self, matches):
        """
        Draw markers for all matched text locations.

        Args:
            matches: List of match dictionaries with x, y, width, height
        """
        self.clear_markers()

        if not self.config.monitor_region:
            return

        # Get region offset
        region_x = self.config.monitor_region['left']
        region_y = self.config.monitor_region['top']

        for match in matches:
            # Calculate absolute screen coordinates
            abs_x = region_x + match['x']
            abs_y = region_y + match['y']

            if self.config.marker_type == "dot":
                # Draw a red dot at the center of the text
                center_x = abs_x + match['width'] // 2
                center_y = abs_y + match['height'] // 2
                size = self.config.marker_size

                marker = self.canvas.create_oval(
                    center_x - size // 2,
                    center_y - size // 2,
                    center_x + size // 2,
                    center_y + size // 2,
                    fill=self.config.marker_color,
                    outline=self.config.marker_color
                )
                self.markers.append(marker)

            elif self.config.marker_type == "rectangle":
                # Draw a rectangle around the text
                marker = self.canvas.create_rectangle(
                    abs_x,
                    abs_y,
                    abs_x + match['width'],
                    abs_y + match['height'],
                    outline=self.config.marker_color,
                    width=2,
                    fill=''
                )
                self.markers.append(marker)

    def update(self):
        """Update the overlay window."""
        self.root.update()

    def show(self):
        """Show the overlay window."""
        self.root.deiconify()

    def hide(self):
        """Hide the overlay window."""
        self.root.withdraw()

    def destroy(self):
        """Close the overlay window."""
        self.root.destroy()
