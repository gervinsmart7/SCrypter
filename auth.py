import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
from database import DatabaseManager

class AuthWindow:
    def __init__(self, root, db_path, on_login_success):
        self.root = root
        self.db_path = db_path
        self.on_login_success = on_login_success
        self.db_manager = DatabaseManager(db_path)

        self.root.title("SCrypter - Login / Signup")
        self.root.geometry("450x420")        # Larger window
        self.root.resizable(True, True)      # Allow resizing
        self.root.minsize(420, 400)

        # Title
        title = ttk.Label(self.root, text="🔒 SCrypter", font=("Times New Roman", 22, "bold"))
        title.pack(pady=25)

        subtitle = ttk.Label(self.root, text="Secure File & Text Encryption", font=("Times New Roman", 11))
        subtitle.pack(pady=(0, 30))

        # Login Section
        login_frame = ttk.LabelFrame(self.root, text=" Login ", padding=20)
        login_frame.pack(fill="x", padx=50, pady=10)

        ttk.Label(login_frame, text="Username:", font=("Times New Roman", 10)).pack(anchor="w", pady=(0,5))
        self.username_entry = ttk.Entry(login_frame, width=40, font=("Times New Roman", 10))
        self.username_entry.pack(pady=5)

        ttk.Label(login_frame, text="Password:", font=("Times New Roman", 10)).pack(anchor="w", pady=(10,5))
        self.password_entry = ttk.Entry(login_frame, show="*", width=40, font=("Times New Roman", 10))
        self.password_entry.pack(pady=5)

        ttk.Button(login_frame, text="Login", command=self.login, width=25).pack(pady=20)

        # Signup Section
        signup_frame = ttk.LabelFrame(self.root, text=" New User? ", padding=20)
        signup_frame.pack(fill="x", padx=50, pady=15)

        ttk.Button(signup_frame, text="Create New Account", command=self.show_signup, width=30).pack(pady=10)

        # Status
        self.status_label = ttk.Label(self.root, text="", foreground="red", font=("Times New Roman", 10))
        self.status_label.pack(pady=15)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            self.status_label.config(text="Please enter username and password")
            return

        if self.db_manager.verify_user(username, password):
            self.status_label.config(text="Login successful!", foreground="green")
            self.root.after(800, lambda: self.on_login_success(username))
        else:
            self.status_label.config(text="Invalid username or password", foreground="red")

    def show_signup(self):
        signup_win = tk.Toplevel(self.root)
        signup_win.title("Create Account")
        signup_win.geometry("400x320")
        signup_win.resizable(False, False)

        ttk.Label(signup_win, text="Create New Account", font=("Times New Roman", 14, "bold")).pack(pady=20)

        ttk.Label(signup_win, text="Username:").pack(anchor="w", padx=50, pady=(10,5))
        username_entry = ttk.Entry(signup_win, width=35)
        username_entry.pack(pady=5, padx=50)

        ttk.Label(signup_win, text="Password:").pack(anchor="w", padx=50, pady=(10,5))
        password_entry = ttk.Entry(signup_win, show="*", width=35)
        password_entry.pack(pady=5, padx=50)

        def create_account():
            u = username_entry.get().strip()
            p = password_entry.get().strip()
            if u and p:
                if self.db_manager.add_user(u, p):
                    messagebox.showinfo("Success", "Account created successfully!\nYou can now login.")
                    signup_win.destroy()
                else:
                    messagebox.showerror("Error", "Username already exists!")
            else:
                messagebox.showwarning("Warning", "Please fill both fields")

        ttk.Button(signup_win, text="Create Account", command=create_account).pack(pady=25)

# For testing only
if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    AuthWindow(tk.Toplevel(root), "scrypter.db", lambda u: print(f"Logged in as {u}"))
    root.mainloop()