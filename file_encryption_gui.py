import sys
import os
import time
import platform
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser
import logging
import base64
from file_encryption import FileEncryption
from auth import AuthWindow
from database import DatabaseManager

class FileEncryptionApp:
    def __init__(self, root, username):
        self.root = root
        self.username = username
        self.root.title(f"SCrypter - Logged in as {username}")
        self.root.geometry("850x550")      # Larger default size
        self.root.minsize(700, 500)

        print(f"Initializing main app for user: {username}")

        self.db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrypter.db")
        self.config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        self.db_manager = DatabaseManager(self.db_path)

        try:
            self.load_config()
        except Exception as e:
            print(f"Config load error: {e}")
            self.config = {
                "default_output_dir": "",
                "last_input_mode": "file",
                "compress_files": False,
                "decompress_files": False,
                "log_to_file": False,
                "log_file_path": "scrypter.log"
            }

        self.setup_logging()

        # Colors
        self.main_bg = '#d9e6f2'
        self.header_bg = '#4682b4'
        self.header_fg = '#ffffff'
        self.input_fg = '#333333'
        self.input_cursor = 'black'
        self.browse_bg = '#ff8c00'
        self.process_bg = '#32cd32'
        self.clear_bg = '#ff4040'

        self.root.configure(bg=self.main_bg)

        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Transparent sections
        self.style.configure('TLabel', font=("Times New Roman", 11))
        self.style.configure('TButton', padding=6, borderwidth=2, relief='raised')
        self.style.configure('Section.TFrame', background=self.main_bg, relief='raised', borderwidth=2, padding=10)
        self.style.configure('Header.TFrame', background=self.header_bg, relief='raised', borderwidth=2)
        self.style.configure('Header.TLabel', font=("Times New Roman", 18, "bold"), background=self.header_bg, foreground=self.header_fg)

        try:
            # Header
            header = ttk.Frame(self.root, style='Header.TFrame')
            header.pack(fill='x', padx=8, pady=8)
            ttk.Label(header, text="🔒 SCrypter", style='Header.TLabel').pack(pady=8)
            ttk.Label(header, text="Securely Encrypt & Decrypt Your Files or Text", 
                     font=("Times New Roman", 11)).pack()

            # Main scrollable area
            main_container = ttk.Frame(self.root)
            main_container.pack(fill='both', expand=True, padx=10, pady=5)

            self.canvas = tk.Canvas(main_container, bg=self.main_bg, highlightthickness=1)
            scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=self.canvas.yview)
            self.scrollable_frame = ttk.Frame(self.canvas)

            self.scrollable_frame.bind(
                "<Configure>",
                lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
            )

            self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
            self.canvas.configure(yscrollcommand=scrollbar.set)

            self.canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            self.bind_scroll_events()

            # Build content
            self.build_main_content()

            print("GUI built successfully")

        except Exception as e:
            print(f"GUI build error: {e}")
            messagebox.showerror("Error", f"Failed to build interface: {str(e)}")

    def build_main_content(self):
        """Build all the main interface sections"""
        content = ttk.Frame(self.scrollable_frame)
        content.pack(fill='both', expand=True, padx=5, pady=5)

        # Left Column
        left = ttk.Frame(content)
        left.pack(side='left', fill='both', expand=True, padx=(0, 10))

        # Operation
        op_frame = ttk.LabelFrame(left, text="🔧 Operation", style='Section.TFrame')
        op_frame.pack(fill='x', pady=6)
        self.choice_var = tk.StringVar(value="1")
        ttk.Radiobutton(op_frame, text="Encrypt", variable=self.choice_var, value="1").pack(anchor='w')
        ttk.Radiobutton(op_frame, text="Decrypt", variable=self.choice_var, value="2").pack(anchor='w')

        # Input Mode
        mode_frame = ttk.LabelFrame(left, text="📋 Input Mode", style='Section.TFrame')
        mode_frame.pack(fill='x', pady=6)
        self.input_mode_var = tk.StringVar(value="file")
        ttk.Radiobutton(mode_frame, text="File", variable=self.input_mode_var, value="file", command=self.toggle_input_mode).pack(anchor='w')
        ttk.Radiobutton(mode_frame, text="Text", variable=self.input_mode_var, value="text", command=self.toggle_input_mode).pack(anchor='w')

        # Input File
        self.input_file_frame = ttk.LabelFrame(left, text="📂 Input File(s)", style='Section.TFrame')
        self.input_file_frame.pack(fill='x', pady=6)
        ttk.Label(self.input_file_frame, text="Select file(s):").pack(anchor='w')
        self.file_entry = ttk.Entry(self.input_file_frame)
        self.file_entry.pack(fill='x', pady=5)
        ttk.Button(self.input_file_frame, text="Browse", command=self.browse_file).pack()

        # Password
        pw_frame = ttk.LabelFrame(left, text="🔑 Password", style='Section.TFrame')
        pw_frame.pack(fill='x', pady=6)
        ttk.Label(pw_frame, text="Enter Password:").pack(anchor='w')
        self.password_entry = ttk.Entry(pw_frame, show="*")
        self.password_entry.pack(fill='x', pady=5)

        # Right Column
        right = ttk.Frame(content)
        right.pack(side='right', fill='both', expand=True)

        # Output
        out_frame = ttk.LabelFrame(right, text="💾 Output", style='Section.TFrame')
        out_frame.pack(fill='x', pady=6)
        self.output_entry = ttk.Entry(out_frame)
        self.output_entry.pack(fill='x', pady=5)
        ttk.Button(out_frame, text="Browse Output", command=self.browse_output_file).pack()

        # Process Buttons
        btn_frame = ttk.Frame(right)
        btn_frame.pack(pady=15)
        ttk.Button(btn_frame, text="Process", command=self.process, style='Process.TButton').pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_fields).pack(side='left', padx=5)

        self.toggle_input_mode()

    def bind_scroll_events(self):
        system = platform.system()
        widgets = [self.canvas, self.root]
        for w in widgets:
            if system in ["Windows", "Darwin"]:
                w.bind_all("<MouseWheel>", self.on_mousewheel)
            else:
                w.bind_all("<Button-4>", self.on_mousewheel)
                w.bind_all("<Button-5>", self.on_mousewheel)

    def on_mousewheel(self, event):
        delta = -1 * (event.delta // 120) if platform.system() in ["Windows", "Darwin"] else (-1 if event.num == 5 else 1)
        self.canvas.yview_scroll(delta, "units")
        return "break"

    # Placeholder methods (add more as needed)
    def toggle_input_mode(self): pass
    def browse_file(self): pass
    def browse_output_file(self): pass
    def process(self): pass
    def clear_fields(self): pass
    def load_config(self): pass
    def setup_logging(self): pass
    def logout(self): pass

# Run
def start_main_app(root, username):
    root.deiconify()
    app = FileEncryptionApp(root, username)

if __name__ == "__main__":
    try:
        root = tk.Tk()
        root.withdraw()
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scrypter.db")
        AuthWindow(tk.Toplevel(), db_path, lambda u: start_main_app(root, u))
        root.mainloop()
    except Exception as e:
        print(f"Startup error: {e}")