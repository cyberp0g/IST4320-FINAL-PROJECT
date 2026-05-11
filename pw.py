#imports
import tkinter as tk
from tkinter import ttk
import random
import string
import sqlite3


#connect to (or create) a local database file called passwords.db
sql_connect = sqlite3.connect("passwords.db")
cur = sql_connect.cursor()
#SQL CREATE query that creates the table the passwords and other related infomation will be stored
cur.execute("""
    CREATE TABLE IF NOT EXISTS saved_passwords (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        label TEXT,
        password TEXT,
        length INTEGER,
        strength TEXT
    )
""")
sql_connect.commit()

#class that does
class PasswordGenerator:
    """Generates and evaluates passwords."""

    def __init__(self, length=12, use_numbers=True, use_symbols=True):
        """Initialize with default length, and options for numbers and symbols."""
        self.length = length
        self.use_numbers = use_numbers
        self.use_symbols = use_symbols

    def generate(self):
        """Generate a random password based on user preferences."""
        #always includes letters (both lower and uppercase)
        chars = string.ascii_letters
         # Add numbers and symbols based on user choices
        if self.use_numbers:
            chars += string.digits
        if self.use_symbols:
            chars += "!@#$%^&*"
        #picks random characters from the pool and join them into a string, creating the password
        return "".join(random.choice(chars) for _ in range(self.length))

    def check_strength(self, password):
        """Returns a strength label based on password criteria."""
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_symbol = any(c in "!@#$%^&*" for c in password)
        score = sum([has_upper, has_lower, has_digit, has_symbol])
        if score == 4 and len(password) >= 16:
            return "Strong"
        elif score >= 3:
            return "Medium"
        else:
            return "Weak"

#Function to save a password to the database using kwargs and a INSERT query
def save_password(**kwargs):
    """Save a password entry to the database."""
    cur.execute(
        "INSERT INTO saved_passwords (label, password, length, strength) VALUES (?, ?, ?, ?)",
        (kwargs.get("label"), kwargs.get("password"), kwargs.get("length"), kwargs.get("strength"))
    )
    sql_connect.commit()

# App UI
main = tk.Tk()
main.title("Password Generator")
main.resizable(False, False)

# Menu bar
menubar = tk.Menu(main)

# unction to open a popup showing all saved passwords or a message saying "No saved passwords yet."
def show_saved():
    win = tk.Toplevel(main)
    win.title("Saved Passwords")
    rows = cur.execute("SELECT label, password, strength FROM saved_passwords").fetchall()
    if not rows:
        tk.Label(win, text="No saved passwords yet.", font=("calibre", 12), padx=20, pady=10).pack()
    for row in rows:
        tk.Label(win, text=f"{row[0]}  |  {row[1]}  |  {row[2]}", font=("calibre", 11), anchor="w", padx=10).pack(fill="x")

#Function to delete all saved passwords from the database
def clear_db():
    cur.execute("DELETE FROM saved_passwords")
    sql_connect.commit()


#Adds menu options under a "File" dropdown
file_menu = tk.Menu(menubar, tearoff=0)
file_menu.add_command(label="View Saved Passwords", command=show_saved)
file_menu.add_separator()
file_menu.add_command(label="Clear All Saved", command=clear_db)
file_menu.add_separator()
file_menu.add_command(label="Exit", command=main.destroy)
menubar.add_cascade(label="File", menu=file_menu)
main.config(menu=menubar)

#Label for the title at the top of the window
tk.Label(main, text="Password Generator", font=("helvetica", 20, "bold"),
         fg="white", bg="#2c3e50", padx=20, pady=10).pack(fill="x")

#Entry field for the password label (e.g. Gmail, Netflix)
tk.Label(main, text="Label this password (e.g. Gmail):", font=("calibre", 11)).pack(pady=(10, 2))
label_var = tk.StringVar()
tk.Entry(main, textvariable=label_var, font=("calibre", 11), width=30).pack()

#Entry field for the desired password length
tk.Label(main, text="Enter password length:", font=("calibre", 11)).pack(pady=(10, 2))
length_var = tk.StringVar(value="12")
tk.Entry(main, textvariable=length_var, font=("calibre", 11), width=10, justify="center").pack()

#creates the button to toggle including numbers for the generated password
numbers_var = tk.BooleanVar(value=True)
tk.Checkbutton(main, text="Include numbers (0-9)", variable=numbers_var, font=("calibre", 11)).pack(pady=(10, 0))

#creates the button to toggle including symbols for the generated password
symbol_var = tk.BooleanVar(value=True)
tk.Checkbutton(main, text="Include symbols (!@#$%^&*)", variable=symbol_var, font=("calibre", 11)).pack()

#Read-only entry field to display the generated password
result_var = tk.StringVar()
tk.Entry(main, textvariable=result_var, font=("calibre", 13, "bold"),
         width=28, state="readonly", justify="center").pack(pady=10)

#label to display the strength message
strength_var = tk.StringVar(value="")
tk.Label(main, textvariable=strength_var, font=("calibre", 11, "italic"), fg="#7f8c8d").pack()

#creates an instance of the class to use when the app is running
generator = PasswordGenerator()

#Generates a password based on the current user settings
def generate():
    #makes sure that the length input is within the specified range
    try:
        length = int(length_var.get())
        if length < 4 or length > 64:
            strength_var.set("Please enter a length between 4 and 64.")
            return
    except ValueError:
        strength_var.set("Please enter a valid number for length.")
        return
    #updates generator settings based on user input
    generator.length = length
    generator.use_numbers = numbers_var.get()
    generator.use_symbols = symbol_var.get()
    #generates and displays the password and its strength
    password = generator.generate()
    strength = generator.check_strength(password)
    result_var.set(password)
    strength_var.set(f"Strength: {strength}")
    
#function copies the generated password to the clipboard when the copy button is pressed
def copy_password():
    main.clipboard_clear()
    main.clipboard_append(result_var.get())
    copy_button.config(text="Copied!")
    #resets the copy button text after 1.5 seconds
    main.after(1500, lambda: copy_button.config(text="Copy"))
    
#function that saves the generated password to the database once the "save password" button is pressed
def save():
    password = result_var.get()
    label = label_var.get() if label_var.get() else "Unlabeled"
    strength = generator.check_strength(password)
    #makes sure there is a password to save
    if not password:
        strength_var.set("Generate a password first!")
        return
    save_password(label=label, password=password, length=len(password), strength=strength)
    strength_var.set("Saved to database!")
    #resets the strength label text after 1.5 seconds
    main.after(1500, lambda: strength_var.set(f"Strength: {strength}"))

#code that creates the generate, copy, and save buttons
tk.Button(main, text="Generate", font=("calibre", 12, "bold"),
          bg="#27ae60", fg="white", width=20, height=2,
          cursor="hand2", activebackground="#2ecc71", command=generate).pack(pady=5)

copy_button = tk.Button(main, text="Copy", font=("calibre", 12),
                        bg="#2980b9", fg="white", width=20, height=2,
                        cursor="hand2", activebackground="#3498db", command=copy_password)
copy_button.pack(pady=5)

tk.Button(main, text="Save Password", font=("calibre", 12),
          bg="#8e44ad", fg="white", width=20, height=2,
          cursor="hand2", activebackground="#9b59b6", command=save).pack(pady=5)

#label that inserts the footer text at the bottom of the window
tk.Label(main, text="File > View Saved Passwords to see your history",
         font=("calibre", 9, "italic"), fg="#95a5a6").pack(pady=(0, 10))

#starts the tkinter event loop
main.mainloop()
#closes the connect to that database when the app is exited
sql_connect.close()
