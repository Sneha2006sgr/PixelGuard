"""
PixelGuard: A Secure Image Steganography Tool
Main GUI Application with Light/Dark Mode Support
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk
import os
import threading

from encryption import EncryptionHandler
from steganography import SteganographyHandler
from utils import (
    read_file, write_file, load_image, save_image,
    format_file_size, validate_image_format
)


class ToolTip:
    """Create tooltips for widgets"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip = None
        self.widget.bind('<Enter>', self.show_tooltip)
        self.widget.bind('<Leave>', self.hide_tooltip)

    def show_tooltip(self, event=None):
        """Display the tooltip"""
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 25

        self.tooltip = tk.Toplevel(self.widget)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")

        label = ttk.Label(
            self.tooltip,
            text=self.text,
            background="#ffffe0",
            foreground="black",
            relief="solid",
            borderwidth=1,
            padding=(5, 2)
        )
        label.pack()
        
    def hide_tooltip(self, event=None):
        """Hide the tooltip"""
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None


class PixelGuardApp:
    """Main application class for PixelGuard"""

    def __init__(self, root):
        """Initialize the application"""
        self.root = root
        self.root.title("PixelGuard - Secure Image Steganography Tool")
        self.root.geometry("1200x800")  # Increased window size for better layout
        self.root.resizable(True, True)

        # Application state
        self.cover_image_path = None
        self.cover_image = None
        self.cover_image_preview = None
        self.secret_file_path = None
        self.secret_data = None
        self.stego_image = None
        self.stego_image_preview = None
        self.preview_size = (300, 300)  # Maximum size for preview images

        # Initialize UI
        self.setup_styles()
        self.create_menu()
        self.create_widgets()
        self.apply_theme()

    def setup_styles(self):
        """Setup custom styles for widgets"""
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Modern and clean colors
        self.colors = {
            'bg': '#ffffff',
            'fg': '#2c3e50',
            'button_bg': '#3498db',
            'button_fg': '#ffffff',
            'button_hover': '#2980b9',
            'entry_bg': '#f8f9fa',
            'entry_fg': '#2c3e50',
            'frame_bg': '#ffffff',
            'text_bg': '#f8f9fa',
            'text_fg': '#2c3e50',
            'accent': '#e74c3c',
            'success': '#2ecc71',
            'border': '#e0e0e0'
        }

    def apply_theme(self):
        """Apply theme to all widgets"""
        # Configure root window
        self.root.configure(bg=self.colors['bg'])

        # Configure modern styles
        self.style.configure('TFrame', background=self.colors['frame_bg'])
        self.style.configure('TLabel', 
            background=self.colors['frame_bg'], 
            foreground=self.colors['fg'],
            font=('Segoe UI', 10)
        )
        
        # Modern button style with hover effect
        self.style.configure('TButton', 
            background=self.colors['button_bg'], 
            foreground=self.colors['button_fg'],
            font=('Segoe UI', 10),
            padding=(20, 10),
            borderwidth=0,
            relief='flat'
        )
        self.style.map('TButton',
            background=[('active', self.colors['button_hover'])],
            relief=[('pressed', 'sunken')]
        )

        # Modern entry style
        self.style.configure('TEntry', 
            fieldbackground=self.colors['entry_bg'], 
            foreground=self.colors['entry_fg'],
            font=('Segoe UI', 10),
            padding=(10, 5),
            borderwidth=1,
            relief='solid'
        )

        # Configure additional styles
        self.style.configure('Header.TLabel',
            font=('Segoe UI', 16, 'bold'),
            padding=(0, 10)
        )
        
        self.style.configure('Info.TLabel',
            font=('Segoe UI', 9),
            foreground=self.colors['fg']
        )

        # Update existing widgets
        if hasattr(self, 'main_frame'):
            self.main_frame.configure(style='TFrame')
            # Add padding to main frame
            self.main_frame.configure(padding=(20, 20))

        if hasattr(self, 'message_text'):
            self.message_text.configure(
                bg=self.colors['text_bg'],
                fg=self.colors['text_fg'],
                font=('Segoe UI', 10),
                relief='solid',
                borderwidth=1,
                padx=10,
                pady=10
            )

        if hasattr(self, 'info_text'):
            self.info_text.configure(
                bg=self.colors['text_bg'],
                fg=self.colors['text_fg'],
                font=('Segoe UI', 10),
                relief='solid',
                borderwidth=1,
                padx=10,
                pady=10
            )


        
    def update_progress(self, progress, status=None):
        """Update progress bar and status text"""
        self.progress_var.set(progress)
        if status:
            self.status_var.set(status)
        self.root.update_idletasks()  # Force GUI update
        
    def create_image_preview(self, image_path):
        """Create a scaled preview of the image"""
        if not image_path or not os.path.exists(image_path):
            return None
            
        try:
            with Image.open(image_path) as img:
                # Calculate aspect ratio
                width, height = img.size
                ratio = min(self.preview_size[0]/width, self.preview_size[1]/height)
                new_size = (int(width * ratio), int(height * ratio))
                
                # Resize image maintaining aspect ratio
                preview = img.resize(new_size, Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(preview)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create image preview: {str(e)}")
            return None
            
    def update_preview(self, image_path, is_cover=True):
        """Update the image preview in the UI"""
        if is_cover:
            self.cover_image_preview = self.create_image_preview(image_path)
            if self.cover_image_preview and hasattr(self, 'cover_preview_label'):
                self.cover_preview_label.configure(image=self.cover_image_preview)
                self.cover_preview_label.image = self.cover_image_preview
        else:
            self.stego_image_preview = self.create_image_preview(image_path)
            if self.stego_image_preview and hasattr(self, 'stego_preview_label'):
                self.stego_preview_label.configure(image=self.stego_image_preview)
                self.stego_preview_label.image = self.stego_image_preview
                
    def setup_preview_frames(self):
        """Create frames for image previews"""
        # Cover image preview frame
        cover_preview_frame = ttk.LabelFrame(self.main_frame, text="Cover Image Preview")
        cover_preview_frame.grid(row=0, column=1, padx=10, pady=5, sticky='nsew')
        self.cover_preview_label = ttk.Label(cover_preview_frame)
        self.cover_preview_label.pack(padx=5, pady=5)
        
        # Stego image preview frame
        stego_preview_frame = ttk.LabelFrame(self.main_frame, text="Stego Image Preview")
        stego_preview_frame.grid(row=1, column=1, padx=10, pady=5, sticky='nsew')
        self.stego_preview_label = ttk.Label(stego_preview_frame)
        self.stego_preview_label.pack(padx=5, pady=5)
        self.apply_theme()

    def create_menu(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Exit", command=self.root.quit)



        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def create_widgets(self):
        """Create all GUI widgets with improved layout"""
        # Main container with increased padding
        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights for responsive layout
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)  # For preview panel

        # Header with app title and theme toggle
        header_frame = ttk.Frame(self.main_frame)
        header_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        header_frame.columnconfigure(1, weight=1)

        # Title with modern styling and subtitle
        title_label = ttk.Label(
            header_frame,
            text="PixelGuard - Secure Image Steganography",
            style='Header.TLabel'
        )
        title_label.grid(row=0, column=0, sticky=tk.W)
        
        # Subtitle/Help text
        subtitle_label = ttk.Label(
            header_frame,
            text="Securely hide messages & files in images using AES-256 encryption",
            style='Info.TLabel'
        )
        subtitle_label.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))



        # Notebook for tabs
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        self.main_frame.rowconfigure(1, weight=1)

        # Create tabs
        self.create_embed_tab()
        self.create_extract_tab()

        # Progress frame
        progress_frame = ttk.Frame(self.main_frame)
        progress_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        progress_frame.columnconfigure(1, weight=1)

        # Status bar with progress
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(
            progress_frame,
            textvariable=self.status_var,
            anchor=tk.W
        )
        status_bar.grid(row=0, column=0, sticky=(tk.W,), padx=(0, 10))

        # Progress bar
        self.progress_var = tk.DoubleVar(value=0.0)
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            variable=self.progress_var
        )
        self.progress_bar.grid(row=0, column=1, sticky=(tk.W, tk.E))

    def create_embed_tab(self):
        """Create the embed data tab"""
        embed_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(embed_frame, text="Embed Data")

        # Configure grid
        embed_frame.columnconfigure(0, weight=1)

        # Cover image section
        image_frame = ttk.LabelFrame(embed_frame, text="1. Select Cover Image", padding="10")
        image_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        image_frame.columnconfigure(1, weight=1)

        self.image_path_var = tk.StringVar(value="No image selected")
        ttk.Label(image_frame, text="Image:").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(image_frame, textvariable=self.image_path_var).grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        browse_btn = ttk.Button(image_frame, text="Browse", command=self.select_cover_image)
        browse_btn.grid(row=0, column=2, padx=(10, 0))
        ToolTip(browse_btn, "Select an image file (PNG, JPEG, or BMP) to hide data in")

        self.image_info_var = tk.StringVar(value="")
        ttk.Label(image_frame, textvariable=self.image_info_var, foreground='blue').grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))

        # Secret data section
        data_frame = ttk.LabelFrame(embed_frame, text="2. Select Secret Data", padding="10")
        data_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        data_frame.columnconfigure(0, weight=1)
        embed_frame.rowconfigure(1, weight=1)

        # Radio buttons for input type
        self.input_type_var = tk.StringVar(value="text")
        radio_frame = ttk.Frame(data_frame)
        radio_frame.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        ttk.Radiobutton(radio_frame, text="Text Message", variable=self.input_type_var, value="text", command=self.toggle_input_type).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(radio_frame, text="File", variable=self.input_type_var, value="file", command=self.toggle_input_type).pack(side=tk.LEFT)

        # Text input
        self.text_frame = ttk.Frame(data_frame)
        self.text_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.text_frame.columnconfigure(0, weight=1)
        self.text_frame.rowconfigure(0, weight=1)
        data_frame.rowconfigure(1, weight=1)

        ttk.Label(self.text_frame, text="Enter secret message:").grid(row=0, column=0, sticky=tk.W)
        self.message_text = scrolledtext.ScrolledText(self.text_frame, height=8, wrap=tk.WORD)
        self.message_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(5, 0))

        # File input
        self.file_frame = ttk.Frame(data_frame)
        self.file_path_var = tk.StringVar(value="No file selected")
        ttk.Label(self.file_frame, text="File:").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(self.file_frame, textvariable=self.file_path_var).grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        ttk.Button(self.file_frame, text="Browse", command=self.select_secret_file).grid(row=0, column=2, padx=(10, 0))

        # Passphrase section
        pass_frame = ttk.LabelFrame(embed_frame, text="3. Enter Passphrase", padding="10")
        pass_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        pass_frame.columnconfigure(1, weight=1)

        ttk.Label(pass_frame, text="Passphrase:").grid(row=0, column=0, sticky=tk.W)
        self.embed_pass_var = tk.StringVar()
        self.embed_pass_entry = ttk.Entry(pass_frame, textvariable=self.embed_pass_var, show="*", width=40)
        self.embed_pass_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 10))

        self.show_pass_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(pass_frame, text="Show", variable=self.show_pass_var, command=self.toggle_password_visibility).grid(row=0, column=2)

        # Embed button
        embed_button = ttk.Button(embed_frame, text="Embed Data", command=self.embed_data)
        embed_button.grid(row=3, column=0, pady=(0, 10))

        # Progress bar
        self.embed_progress = ttk.Progressbar(embed_frame, mode='indeterminate')
        self.embed_progress.grid(row=4, column=0, sticky=(tk.W, tk.E))

    def create_extract_tab(self):
        """Create the extract data tab"""
        extract_frame = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(extract_frame, text="Extract Data")

        # Configure grid
        extract_frame.columnconfigure(0, weight=1)
        extract_frame.rowconfigure(2, weight=1)

        # Stego image section
        stego_frame = ttk.LabelFrame(extract_frame, text="1. Select Stego Image", padding="10")
        stego_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        stego_frame.columnconfigure(1, weight=1)

        self.stego_path_var = tk.StringVar(value="No image selected")
        ttk.Label(stego_frame, text="Image:").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(stego_frame, textvariable=self.stego_path_var).grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        ttk.Button(stego_frame, text="Browse", command=self.select_stego_image).grid(row=0, column=2, padx=(10, 0))

        # Passphrase section
        pass_frame = ttk.LabelFrame(extract_frame, text="2. Enter Passphrase", padding="10")
        pass_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        pass_frame.columnconfigure(1, weight=1)

        ttk.Label(pass_frame, text="Passphrase:").grid(row=0, column=0, sticky=tk.W)
        self.extract_pass_var = tk.StringVar()
        self.extract_pass_entry = ttk.Entry(pass_frame, textvariable=self.extract_pass_var, show="*", width=40)
        self.extract_pass_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 10))

        self.show_extract_pass_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(pass_frame, text="Show", variable=self.show_extract_pass_var, command=self.toggle_extract_password_visibility).grid(row=0, column=2)

        # Extracted data section
        result_frame = ttk.LabelFrame(extract_frame, text="3. Extracted Data", padding="10")
        result_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(1, weight=1)

        self.info_text = scrolledtext.ScrolledText(result_frame, height=12, wrap=tk.WORD, state='disabled')
        self.info_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Buttons
        button_frame = ttk.Frame(extract_frame)
        button_frame.grid(row=3, column=0, pady=(0, 10))

        ttk.Button(button_frame, text="Extract Data", command=self.extract_data).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Save Extracted Data", command=self.save_extracted_data).pack(side=tk.LEFT)

        # Progress bar
        self.extract_progress = ttk.Progressbar(extract_frame, mode='indeterminate')
        self.extract_progress.grid(row=4, column=0, sticky=(tk.W, tk.E))

    def toggle_input_type(self):
        """Toggle between text and file input"""
        if self.input_type_var.get() == "text":
            self.file_frame.grid_remove()
            self.text_frame.grid()
        else:
            self.text_frame.grid_remove()
            self.file_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))

    def toggle_password_visibility(self):
        """Toggle passphrase visibility in embed tab"""
        if self.show_pass_var.get():
            self.embed_pass_entry.config(show="")
        else:
            self.embed_pass_entry.config(show="*")

    def toggle_extract_password_visibility(self):
        """Toggle passphrase visibility in extract tab"""
        if self.show_extract_pass_var.get():
            self.extract_pass_entry.config(show="")
        else:
            self.extract_pass_entry.config(show="*")

    def select_cover_image(self):
        """Select cover image for embedding"""
        file_path = filedialog.askopenfilename(
            title="Select Cover Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp"), ("All Files", "*.*")]
        )

        if file_path:
            try:
                # Validate image format
                if not validate_image_format(file_path):
                    messagebox.showerror("Error", "Unsupported image format. Please select PNG, JPEG, or BMP.")
                    return

                # Load image
                self.cover_image = load_image(file_path)
                self.cover_image_path = file_path

                # Update UI
                self.image_path_var.set(os.path.basename(file_path))

                # Calculate capacity
                capacity = SteganographyHandler.calculate_capacity(self.cover_image)
                width, height = self.cover_image.size
                self.image_info_var.set(f"Size: {width}x{height} | Capacity: {format_file_size(capacity)}")

                self.status_var.set(f"Cover image loaded: {os.path.basename(file_path)}")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")

    def select_secret_file(self):
        """Select secret file to embed"""
        file_path = filedialog.askopenfilename(
            title="Select Secret File",
            filetypes=[("All Files", "*.*")]
        )

        if file_path:
            try:
                # Check file size
                file_size = os.path.getsize(file_path)
                if file_size > SteganographyHandler.MAX_FILE_SIZE:
                    messagebox.showerror("Error", f"File size exceeds 10 KB limit. Selected file: {format_file_size(file_size)}")
                    return

                self.secret_file_path = file_path
                self.file_path_var.set(f"{os.path.basename(file_path)} ({format_file_size(file_size)})")
                self.status_var.set(f"Secret file selected: {os.path.basename(file_path)}")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {str(e)}")

    def select_stego_image(self):
        """Select stego image for extraction"""
        file_path = filedialog.askopenfilename(
            title="Select Stego Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp"), ("All Files", "*.*")]
        )

        if file_path:
            try:
                # Validate and load image
                if not validate_image_format(file_path):
                    messagebox.showerror("Error", "Unsupported image format.")
                    return

                self.stego_image = load_image(file_path)
                self.stego_path_var.set(os.path.basename(file_path))
                self.status_var.set(f"Stego image loaded: {os.path.basename(file_path)}")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")

    def embed_data(self):
        """Embed data into cover image"""
        # Validate inputs
        if not self.cover_image:
            messagebox.showerror("Error", "Please select a cover image first.")
            return

        passphrase = self.embed_pass_var.get()
        if not passphrase:
            messagebox.showerror("Error", "Please enter a passphrase.")
            return

        # Get secret data
        try:
            if self.input_type_var.get() == "text":
                message = self.message_text.get("1.0", tk.END).strip()
                if not message:
                    messagebox.showerror("Error", "Please enter a message.")
                    return
                secret_data = message.encode('utf-8')
            else:
                if not self.secret_file_path:
                    messagebox.showerror("Error", "Please select a secret file.")
                    return
                secret_data = read_file(self.secret_file_path)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read secret data: {str(e)}")
            return

        # Run embedding in separate thread
        def embed_thread():
            try:
                self.status_var.set("Encrypting data...")
                self.embed_progress.start(10)

                # Encrypt data
                encrypted_data = EncryptionHandler.encrypt(secret_data, passphrase)

                self.status_var.set("Embedding data into image...")

                # Embed data
                stego_image = SteganographyHandler.embed_data(self.cover_image, encrypted_data)

                self.embed_progress.stop()
                self.status_var.set("Saving stego image...")

                # Save stego image
                save_path = filedialog.asksaveasfilename(
                    title="Save Stego Image",
                    defaultextension=".png",
                    filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg"), ("All Files", "*.*")]
                )

                if save_path:
                    # Use PNG for lossless compression
                    save_image(stego_image, save_path, format='PNG')
                    self.status_var.set("Success! Data embedded.")
                    messagebox.showinfo("Success", f"Data successfully embedded and saved to:\n{save_path}")
                else:
                    self.status_var.set("Save cancelled.")

            except Exception as e:
                self.embed_progress.stop()
                self.status_var.set("Embedding failed.")
                messagebox.showerror("Error", f"Failed to embed data: {str(e)}")

        thread = threading.Thread(target=embed_thread)
        thread.daemon = True
        thread.start()

    def extract_data(self):
        """Extract data from stego image"""
        # Validate inputs
        if not self.stego_image:
            messagebox.showerror("Error", "Please select a stego image first.")
            return

        passphrase = self.extract_pass_var.get()
        if not passphrase:
            messagebox.showerror("Error", "Please enter the passphrase.")
            return

        # Run extraction in separate thread
        def extract_thread():
            try:
                self.status_var.set("Extracting data from image...")
                self.extract_progress.start(10)

                # Extract data
                encrypted_data = SteganographyHandler.extract_data(self.stego_image)

                self.status_var.set("Decrypting data...")

                # Decrypt data
                self.secret_data = EncryptionHandler.decrypt(encrypted_data, passphrase)

                self.extract_progress.stop()
                self.status_var.set("Data extracted successfully.")

                # Display extracted data
                self.info_text.config(state='normal')
                self.info_text.delete("1.0", tk.END)

                # Try to decode as text
                try:
                    text_data = self.secret_data.decode('utf-8')
                    self.info_text.insert("1.0", f"Extracted Text ({format_file_size(len(self.secret_data))}):\n\n{text_data}")
                except:
                    self.info_text.insert("1.0", f"Extracted Binary Data ({format_file_size(len(self.secret_data))})\n\nUse 'Save Extracted Data' to save to file.")

                self.info_text.config(state='disabled')
                messagebox.showinfo("Success", "Data extracted successfully!")

            except ValueError as e:
                self.extract_progress.stop()
                self.status_var.set("Extraction failed.")
                messagebox.showerror("Error", f"Failed to extract data: {str(e)}\n\nPossible causes:\n- Wrong passphrase\n- Image does not contain hidden data\n- Image is corrupted")
            except Exception as e:
                self.extract_progress.stop()
                self.status_var.set("Extraction failed.")
                messagebox.showerror("Error", f"Failed to extract data: {str(e)}")

        thread = threading.Thread(target=extract_thread)
        thread.daemon = True
        thread.start()

    def save_extracted_data(self):
        """Save extracted data to file"""
        if not hasattr(self, 'secret_data') or not self.secret_data:
            messagebox.showerror("Error", "No extracted data to save. Please extract data first.")
            return

        save_path = filedialog.asksaveasfilename(
            title="Save Extracted Data",
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt"), ("Binary File", "*.bin"), ("All Files", "*.*")]
        )

        if save_path:
            try:
                write_file(save_path, self.secret_data)
                messagebox.showinfo("Success", f"Data saved to:\n{save_path}")
                self.status_var.set("Extracted data saved.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save data: {str(e)}")

    def show_about(self):
        """Show about dialog"""
        about_text = """PixelGuard v1.0

A Secure Image Steganography Tool

Features:
- AES-256 encryption
- LSB steganography
- Support for PNG, JPEG, BMP images
- Light and Dark mode
- Maximum file size: 10 KB

Developed with Python, Tkinter, and Cryptography
"""
        messagebox.showinfo("About PixelGuard", about_text)


def main():
    """Main entry point"""
    root = tk.Tk()
    app = PixelGuardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
