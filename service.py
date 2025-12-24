import sqlite3
import uuid
import subprocess
import datetime

DB_NAME = "smartqueue.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def list_service_points():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ServicePoints")
    rows = cursor.fetchall()
    conn.close()
    return rows

def assign_customer():
    points = list_service_points()

    # Prepare input for C++ program
    input_data = f"{len(points)}\n"
    for p in points:
        # id, current_load, avg_service_time (hardcoded as 2.0 for now)
        input_data += f"{p[0]} {p[2]} 2.0\n"

    # Run C++ program (Windows: use load_balancer.exe)
    result = subprocess.run(
        ["load_balancer.exe"], input=input_data.encode(),
        stdout=subprocess.PIPE
    )
    best_id = int(result.stdout.decode().strip())

    # Update DB
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT current_load FROM ServicePoints WHERE id=?", (best_id,))
    (load,) = cursor.fetchone()
    cursor.execute("UPDATE ServicePoints SET current_load=? WHERE id=?", (load + 1, best_id))

    # Generate unique token automatically
    token = str(uuid.uuid4())[:8].upper()

    # Record in CustomerHistory with timestamp
    cursor.execute(
        "INSERT INTO CustomerHistory (token, service_point_id, timestamp) VALUES (?, ?, ?)",
        (token, best_id, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

    return best_id, token

def serve_customer(sp_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT current_load FROM ServicePoints WHERE id=?", (sp_id,))
    (load,) = cursor.fetchone()
    if load > 0:
        cursor.execute("UPDATE ServicePoints SET current_load=? WHERE id=?", (load - 1, sp_id))
        cursor.execute("INSERT INTO QueueStats (service_point_id) VALUES (?)", (sp_id,))
    conn.commit()
    conn.close()

def get_stats(sp_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM QueueStats WHERE service_point_id=?", (sp_id,))
    (count,) = cursor.fetchone()
    conn.close()
    return count

def get_customer_history():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT token, service_point_id, timestamp FROM CustomerHistory ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def find_customer(token):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT token, service_point_id, timestamp FROM CustomerHistory WHERE token=?", (token,))
    row = cursor.fetchone()
    conn.close()
    return row
