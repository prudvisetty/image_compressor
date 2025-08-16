import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os
from pathlib import Path

class ImageCompressor:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Compressor")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Variables
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.quality = tk.IntVar(value=85)
        self.compression_type = tk.StringVar(value="JPEG")
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="🖼️ Image Compressor", 
                               font=('Arial', 24, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 30))
        
        # Input file selection
        ttk.Label(main_frame, text="Input Image:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.input_path, width=50).grid(row=1, column=1, pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_input).grid(row=1, column=2, padx=(10, 0), pady=5)
        
        # Output file selection
        ttk.Label(main_frame, text="Output Path:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.output_path, width=50).grid(row=2, column=1, pady=5)
        ttk.Button(main_frame, text="Browse", command=self.browse_output).grid(row=2, column=2, padx=(10, 0), pady=5)
        
        # Compression settings
        settings_frame = ttk.LabelFrame(main_frame, text="Compression Settings", padding="10")
        settings_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=20)
        
        # Quality slider
        ttk.Label(settings_frame, text="Quality:").grid(row=0, column=0, sticky=tk.W)
        quality_scale = ttk.Scale(settings_frame, from_=1, to=100, variable=self.quality, 
                                 orient=tk.HORIZONTAL, length=200)
        quality_scale.grid(row=0, column=1, padx=(10, 0))
        ttk.Label(settings_frame, textvariable=tk.StringVar(value=f"{self.quality.get()}%")).grid(row=0, column=2, padx=(10, 0))
        
        # Format selection
        ttk.Label(settings_frame, text="Format:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        format_combo = ttk.Combobox(settings_frame, textvariable=self.compression_type, 
                                   values=["JPEG", "PNG", "WebP"], state="readonly")
        format_combo.grid(row=1, column=1, padx=(10, 0), pady=(10, 0))
        
        # Compress button
        compress_btn = ttk.Button(main_frame, text="�� Compress Image", 
                                 command=self.compress_image, style='Accent.TButton')
        compress_btn.grid(row=4, column=0, columnspan=3, pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to compress images", 
                                     font=('Arial', 10))
        self.status_label.grid(row=6, column=0, columnspan=3, pady=10)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
    def browse_input(self):
        filename = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.input_path.set(filename)
            # Auto-set output path
            input_path = Path(filename)
            output_dir = input_path.parent / "compressed"
            output_dir.mkdir(exist_ok=True)
            output_name = f"{input_path.stem}_compressed.{self.compression_type.get().lower()}"
            self.output_path.set(str(output_dir / output_name))
    
    def browse_output(self):
        filename = filedialog.asksaveasfilename(
            title="Save Compressed Image",
            defaultextension=f".{self.compression_type.get().lower()}",
            filetypes=[
                ("JPEG files", "*.jpg"),
                ("PNG files", "*.png"),
                ("WebP files", "*.webp"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.output_path.set(filename)
    
    def compress_image(self):
        if not self.input_path.get() or not self.output_path.get():
            messagebox.showerror("Error", "Please select input and output files")
            return
        
        try:
            self.progress.start()
            self.status_label.config(text="Compressing image...")
            self.root.update()
            
            # Open and compress image
            with Image.open(self.input_path.get()) as img:
                # Convert to RGB if saving as JPEG
                if self.compression_type.get() == "JPEG":
                    if img.mode in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGB')
                
                # Save with compression
                if self.compression_type.get() == "JPEG":
                    img.save(self.output_path.get(), 'JPEG', quality=self.quality.get(), optimize=True)
                elif self.compression_type.get() == "PNG":
                    img.save(self.output_path.get(), 'PNG', optimize=True)
                elif self.compression_type.get() == "WebP":
                    img.save(self.output_path.get(), 'WebP', quality=self.quality.get())
            
            self.progress.stop()
            self.status_label.config(text="✅ Image compressed successfully!")
            
            # Show file size comparison
            original_size = os.path.getsize(self.input_path.get())
            compressed_size = os.path.getsize(self.output_path.get())
            savings = ((original_size - compressed_size) / original_size) * 100
            
            messagebox.showinfo("Success", 
                              f"Image compressed successfully!\n\n"
                              f"Original size: {self.format_size(original_size)}\n"
                              f"Compressed size: {self.format_size(compressed_size)}\n"
                              f"Space saved: {savings:.1f}%")
            
        except Exception as e:
            self.progress.stop()
            self.status_label.config(text="❌ Error occurred during compression")
            messagebox.showerror("Error", f"Failed to compress image:\n{str(e)}")
    
    def format_size(self, size_bytes):
        """Convert bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"

def main():
    root = tk.Tk()
    app = ImageCompressor(root)
    root.mainloop()

if __name__ == "__main__":
    main()