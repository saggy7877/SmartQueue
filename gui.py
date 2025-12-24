import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk   # install with: pip install pillow
import sqlite3
import uuid
import subprocess
import datetime
import threading

DB_NAME = "smartqueue.db"

root: tk.Tk | None = None
queue_text: tk.Text | None = None
history_text: tk.Text | None = None
status_label: tk.Label | None = None
search_entry: tk.Entry | None = None

# ---------------- Database Helpers ----------------
def get_connection():
    return sqlite3.connect(DB_NAME, timeout=5, check_same_thread=False)

def add_customer_to_db(token: str, service_point_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO CustomerHistory (token, service_point_id, timestamp) VALUES (?, ?, ?)",
        (token, service_point_id, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    cursor.execute("UPDATE ServicePoints SET current_load = current_load + 1 WHERE id=?", (service_point_id,))
    conn.commit()
    conn.close()

def serve_customer(service_point_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE ServicePoints SET current_load = current_load - 1 WHERE id=? AND current_load > 0", (service_point_id,))
    cursor.execute("INSERT INTO QueueStats (service_point_id) VALUES (?)", (service_point_id,))
    conn.commit()
    conn.close()

def get_service_points():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, current_load FROM ServicePoints")
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_customer_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM CustomerHistory")
    rows = cursor.fetchall()
    conn.close()
    return rows

def search_customer(token: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM CustomerHistory WHERE token=?", (token,))
    rows = cursor.fetchall()
    conn.close()
    return rows

# ---------------- GUI Functions ----------------
def add_customer():
    def task():
        try:
            service_points = get_service_points()
            if not service_points:
                root.after(0, lambda: status_label.config(text="Error: No service points found"))
                return

            n = len(service_points)
            input_data = f"{n}\n"
            for sp in service_points:
                input_data += f"{sp[0]} {sp[2]} 2.0\n"

            result = subprocess.run(
                ["load_balancer.exe"], input=input_data.encode(),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5
            )

            if result.returncode != 0:
                raise RuntimeError(f"Load balancer failed: {result.stderr.strip()}")

            raw = result.stdout.decode().strip()
            if not raw.isdigit():
                raise ValueError(f"Invalid load balancer output: '{raw}'")

            service_point_id = int(raw)
            valid_ids = {sp[0] for sp in service_points}
            if service_point_id not in valid_ids:
                service_point_id = min(service_points, key=lambda sp: sp[2])[0]

            token = str(uuid.uuid4())[:8].upper()
            root.after(0, lambda: finish_add_customer(token, service_point_id))

        except Exception as e:
            root.after(0, lambda: status_label.config(text=f"Error: {e}"))

    threading.Thread(target=task, daemon=True).start()

def finish_add_customer(token: str, service_point_id: int):
    add_customer_to_db(token, service_point_id)
    status_label.config(text=f"Customer {token} assigned to Service Point {service_point_id}")
    update_display()

def serve_customer_gui(service_point_id: int):
    def task():
        try:
            serve_customer(service_point_id)
            root.after(0, lambda: [
                status_label.config(text=f"Served one customer from Service Point {service_point_id}"),
                update_display()
            ])
        except Exception as e:
            root.after(0, lambda: status_label.config(text=f"Error: {e}"))
    threading.Thread(target=task, daemon=True).start()

def pull_customer(target_counter_id: int):
    service_points = get_service_points()
    busiest = max(service_points, key=lambda sp: sp[2])  # busiest counter
    if busiest[2] > 0 and busiest[0] != target_counter_id:
        serve_customer(busiest[0])  # remove one from busiest
        add_customer_to_db(str(uuid.uuid4())[:8].upper(), target_counter_id)  # add to target
        status_label.config(text=f"Counter {target_counter_id} pulled a customer from {busiest[1]}")
        update_display()
    else:
        status_label.config(text="No customers available to pull")

def update_display():
    service_points = get_service_points()
    display_text = ""
    for sp in service_points:
        display_text += f"{sp[1]}: {sp[2]} waiting\n"
    queue_text.delete("1.0", tk.END)
    queue_text.insert(tk.END, display_text)

def view_history():
    history = get_customer_history()
    history_text.delete("1.0", tk.END)
    for h in history:
        history_text.insert(tk.END, f"Customer {h[1]} → Counter {h[2]} at {h[3]}\n")

def search_customer_gui():
    token = search_entry.get().strip().upper()
    results = search_customer(token)
    history_text.delete("1.0", tk.END)
    if results:
        for r in results:
            history_text.insert(tk.END, f"Customer {r[1]} → Counter {r[2]} at {r[3]}\n")
    else:
        history_text.insert(tk.END, f"No customer found with token {token}\n")

# ---------------- Real-Time Logic ----------------
def auto_refresh():
    update_display()
    root.after(2000, auto_refresh)

def auto_serve():
    service_points = get_service_points()
    for sp in service_points:
        if sp[2] > 0:
            serve_customer(sp[0])
            status_label.config(text=f"Counter {sp[0]} served a customer automatically")
    root.after(150000, auto_serve)

# ---------------- Main GUI ----------------
def start_gui():
    global root, queue_text, history_text, status_label, search_entry

    root = tk.Tk()
    root.title("Smart Queue System")
    root.geometry("700x600")
    root.configure(bg="#f0f0f0")

    # Banner image
    try:
        banner_img = Image.open("smartqueue_banner.png")
        banner_img = banner_img.resize((700, 150))
        banner_photo = ImageTk.PhotoImage(banner_img)
        banner_label = tk.Label(root, image=banner_photo)
        banner_label.image = banner_photo
        banner_label.pack()
    except Exception:
        tk.Label(root, text="SmartQueue Banner Missing",
                 font=("Segoe UI", 14, "bold"), fg="red").pack()

    header = tk.Label(root, text="SmartQueue Management System",
                      bg="#3498db", fg="white",
                      font=("Segoe UI", 18, "bold"))
    header.pack(fill="x")

    notebook = ttk.Notebook(root)
    notebook.pack(expand=True, fill="both", padx=10, pady=10)

    # Queue Tab
    queue_tab = tk.Frame(notebook, bg="#ffffff")
    notebook.add(queue_tab, text="Queue")

    queue_text = tk.Text(queue_tab, height=15, width=70, bg="#fafafa", font=("Segoe UI", 11))
    queue_text.pack(pady=10)

    status_label = tk.Label(queue_tab, text="", fg="#2ecc71", bg="#ffffff", font=("Segoe UI", 12))
    status_label.pack()

    tk.Button(queue_tab, text="Add Customer", bg="#3498db", fg="white",
              font=("Segoe UI", 11, "bold"), command=add_customer).pack(pady=5)

    service_points = get_service_points()
    for sp in service_points:
        sp_id = sp[0]
        tk.Button(queue_tab, text=f"Serve Customer ({sp[1]})",
                  bg="#e74c3c", fg="white", font=("Segoe UI", 11, "bold"),
                  command=lambda sp_id=sp_id: serve_customer_gui(sp_id)).pack(pady=5)

        tk.Button(queue_tab, text=f"Pull Customer to {sp[1]}",
                  bg="#9b59b6", fg="white", font=("Segoe UI", 11, "bold"),
                  command=lambda sp_id=sp_id: pull_customer(sp_id)).pack(pady=5)

    # History Tab
    history_tab = tk.Frame(notebook, bg="#ffffff")
    notebook.add(history_tab, text="History")

    history_text = tk.Text(history_tab, height=15, width=70, bg="#fafafa", font=("Segoe UI", 11))
    history_text.pack(pady=10)

    search_entry = tk.Entry(history_tab, font=("Segoe UI", 11))
    search_entry.pack(pady=5)
    tk.Button(history_tab, text="Search Customer by Token",
              bg="#3498db", fg="white", font=("Segoe UI", 11, "bold"),
              command=search_customer_gui).pack(pady=5)

    tk.Button(history_tab, text="View All History",
              bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"),
              command=view_history).pack(pady=5)

    # Start real-time loops
    update_display()
    auto_refresh()
    auto_serve()

    root.mainloop()

