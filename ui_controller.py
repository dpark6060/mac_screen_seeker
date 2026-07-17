"""Control panel UI for Mac Screen Seeker."""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import mss


class ControlPanel:
    """Main control panel for the application."""

    def __init__(self, config, start_callback, stop_callback):
        """
        Initialize control panel.

        Args:
            config: Config object
            start_callback: Function to call when starting monitoring
            stop_callback: Function to call when stopping monitoring
        """
        self.config = config
        self.start_callback = start_callback
        self.stop_callback = stop_callback

        self.root = tk.Tk()
        self.root.title("Mac Screen Seeker")
        self.root.geometry("450x400")

        self.selection_window = None
        self.setup_ui()

    def setup_ui(self):
        """Create the UI elements."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Region selection
        region_frame = ttk.LabelFrame(main_frame, text="Monitor Region", padding="10")
        region_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.region_label = ttk.Label(region_frame, text="No region selected")
        self.region_label.grid(row=0, column=0, padx=5)

        ttk.Button(
            region_frame,
            text="Select Region",
            command=self.select_region
        ).grid(row=0, column=1, padx=5)

        # Search text
        search_frame = ttk.LabelFrame(main_frame, text="Search Text", padding="10")
        search_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.search_entry = ttk.Entry(search_frame, width=40)
        self.search_entry.grid(row=0, column=0, padx=5)
        self.search_entry.bind('<Return>', lambda e: self.update_search_text())

        ttk.Button(
            search_frame,
            text="Update",
            command=self.update_search_text
        ).grid(row=0, column=1, padx=5)

        # Settings
        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        # Refresh rate
        ttk.Label(settings_frame, text="Refresh Rate (ms):").grid(row=0, column=0, sticky=tk.W)
        self.refresh_var = tk.StringVar(value=str(self.config.refresh_rate))
        refresh_spinbox = ttk.Spinbox(
            settings_frame,
            from_=100,
            to=5000,
            increment=100,
            textvariable=self.refresh_var,
            width=10
        )
        refresh_spinbox.grid(row=0, column=1, sticky=tk.W, padx=5)

        # Marker type
        ttk.Label(settings_frame, text="Marker Type:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.marker_type_var = tk.StringVar(value=self.config.marker_type)
        marker_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.marker_type_var,
            values=["dot", "rectangle"],
            state="readonly",
            width=10
        )
        marker_combo.grid(row=1, column=1, sticky=tk.W, padx=5)

        # Marker size
        ttk.Label(settings_frame, text="Marker Size:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.marker_size_var = tk.StringVar(value=str(self.config.marker_size))
        size_spinbox = ttk.Spinbox(
            settings_frame,
            from_=5,
            to=50,
            increment=5,
            textvariable=self.marker_size_var,
            width=10
        )
        size_spinbox.grid(row=2, column=1, sticky=tk.W, padx=5)

        # Status
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        self.status_label = ttk.Label(status_frame, text="Stopped", foreground="red")
        self.status_label.grid(row=0, column=0)

        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)

        self.start_button = ttk.Button(
            button_frame,
            text="Start",
            command=self.start_monitoring
        )
        self.start_button.grid(row=0, column=0, padx=5)

        self.stop_button = ttk.Button(
            button_frame,
            text="Stop",
            command=self.stop_monitoring,
            state=tk.DISABLED
        )
        self.stop_button.grid(row=0, column=1, padx=5)

    def select_region(self):
        """Open region selection dialog."""
        self.selection_window = RegionSelector(self.root, self.on_region_selected)

    def on_region_selected(self, x, y, width, height):
        """
        Callback when region is selected.

        Args:
            x, y, width, height: Region coordinates
        """
        self.config.set_monitor_region(x, y, width, height)
        self.region_label.config(
            text=f"Region: {width}x{height} at ({x}, {y})"
        )

    def update_search_text(self):
        """Update the search text in config."""
        text = self.search_entry.get()
        self.config.set_search_text(text)

    def start_monitoring(self):
        """Start the monitoring process."""
        # Validate inputs
        if not self.config.monitor_region:
            self.status_label.config(text="Please select a region first!", foreground="red")
            return

        if not self.config.search_text:
            self.status_label.config(text="Please enter search text!", foreground="red")
            return

        # Update settings
        self.config.set_refresh_rate(int(self.refresh_var.get()))
        self.config.marker_type = self.marker_type_var.get()
        self.config.marker_size = int(self.marker_size_var.get())

        # Update UI state
        self.config.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.status_label.config(text="Running", foreground="green")

        # Call callback
        self.start_callback()

    def stop_monitoring(self):
        """Stop the monitoring process."""
        self.config.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Stopped", foreground="red")

        # Call callback
        self.stop_callback()

    def update(self):
        """Update the UI."""
        self.root.update()

    def mainloop(self):
        """Start the UI main loop."""
        self.root.mainloop()


class RegionSelector:
    """Dialog for selecting a screen region."""

    def __init__(self, parent, callback):
        """
        Initialize region selector.

        Args:
            parent: Parent window
            callback: Function to call with selected region
        """
        self.callback = callback

        # Capture screenshot BEFORE creating the window
        with mss.mss() as sct:
            monitor = sct.monitors[1]  # Primary monitor
            screenshot = sct.grab(monitor)
            # Convert to PIL Image
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)

        # Now create window
        self.root = tk.Toplevel(parent)
        self.root.withdraw()  # Hide it initially

        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Resize image to screen if needed
        if img.size != (screen_width, screen_height):
            img = img.resize((screen_width, screen_height), Image.Resampling.LANCZOS)

        # Canvas for drawing selection
        self.canvas = tk.Canvas(
            self.root,
            highlightthickness=0,
            width=screen_width,
            height=screen_height
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Convert to PhotoImage and keep reference
        self.photo = ImageTk.PhotoImage(img, master=self.root)

        # Display screenshot as background
        self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)

        # Semi-transparent overlay
        self.overlay = self.canvas.create_rectangle(
            0, 0, screen_width, screen_height,
            fill='grey',
            stipple='gray50',
            outline=''
        )

        # Selection rectangle
        self.rect = None
        self.start_x = None
        self.start_y = None

        # Bind mouse events
        self.canvas.bind('<Button-1>', self.on_press)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)

        # Instructions
        instructions = tk.Label(
            self.canvas,
            text="Click and drag to select region. Press ESC to cancel.",
            bg='white',
            fg='black',
            font=('Arial', 14),
            padx=10,
            pady=5
        )
        self.canvas.create_window(
            screen_width // 2,
            30,
            window=instructions
        )

        # Bind escape key
        self.root.bind('<Escape>', lambda e: self.root.destroy())

        # Now show the window in fullscreen
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.deiconify()  # Show the window

    def on_press(self, event):
        """Handle mouse press."""
        self.start_x = event.x
        self.start_y = event.y
        # Create selection rectangle with bright outline
        self.rect = self.canvas.create_rectangle(
            self.start_x,
            self.start_y,
            self.start_x,
            self.start_y,
            outline='#00FF00',  # Bright green
            width=3,
            fill=''
        )
        # Bring rect to front
        self.canvas.tag_raise(self.rect)

    def on_drag(self, event):
        """Handle mouse drag."""
        if self.rect:
            # Update rectangle coordinates
            self.canvas.coords(
                self.rect,
                self.start_x,
                self.start_y,
                event.x,
                event.y
            )

    def on_release(self, event):
        """Handle mouse release."""
        if self.rect:
            x1 = min(self.start_x, event.x)
            y1 = min(self.start_y, event.y)
            x2 = max(self.start_x, event.x)
            y2 = max(self.start_y, event.y)

            width = x2 - x1
            height = y2 - y1

            if width > 10 and height > 10:  # Minimum size
                self.callback(x1, y1, width, height)

            self.root.destroy()
