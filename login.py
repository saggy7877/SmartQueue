import tkinter as tk
from tkinter import messagebox
import sqlite3
import gui  # make sure gui.py is in the same folder

DB_NAME = "smartqueue.db"

def check_login(username, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Users WHERE username=? AND password=?", (username, password))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def login():
    user = entry_user.get()
    pwd = entry_pass.get()
    if check_login(user, pwd):
        messagebox.showinfo("Login Success", f"Welcome {user}!")
        root.destroy()
        gui.start_gui()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

root = tk.Tk()
root.title("Smart Queue Login")
root.geometry("400x250")
root.configure(bg="#f0f0f0")

# Heading
heading = tk.Label(root, text="Welcome to SmartQueue Management System",
                   font=("Segoe UI", 14, "bold"), fg="#3498db", bg="#f0f0f0")
heading.pack(pady=15)

tk.Label(root, text="Username", bg="#f0f0f0").pack(pady=5)
entry_user = tk.Entry(root)
entry_user.pack(pady=5)

tk.Label(root, text="Password", bg="#f0f0f0").pack(pady=5)
entry_pass = tk.Entry(root, show="*")
entry_pass.pack(pady=5)

tk.Button(root, text="Login", command=login, bg="#3498db", fg="white").pack(pady=10)

root.mainloop()
