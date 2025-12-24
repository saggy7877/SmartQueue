import sqlite3

conn = sqlite3.connect("smartqueue.db")
cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")
cursor.execute("INSERT OR IGNORE INTO Users (username, password) VALUES (?, ?)", ("admin", "admin123"))

# ServicePoints table
cursor.execute("""
CREATE TABLE IF NOT EXISTS ServicePoints (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    current_load INTEGER DEFAULT 0
)
""")
# Insert counters if they don't exist
cursor.execute("INSERT OR IGNORE INTO ServicePoints (id, name, current_load) VALUES (1, 'Counter 1', 0)")
cursor.execute("INSERT OR IGNORE INTO ServicePoints (id, name, current_load) VALUES (2, 'Counter 2', 0)")
cursor.execute("INSERT OR IGNORE INTO ServicePoints (id, name, current_load) VALUES (3, 'Counter 3', 0)")

# CustomerHistory table
cursor.execute("""
CREATE TABLE IF NOT EXISTS CustomerHistory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token TEXT NOT NULL,
    service_point_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL
)
""")

# QueueStats table
cursor.execute("""
CREATE TABLE IF NOT EXISTS QueueStats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_point_id INTEGER NOT NULL
)
""")

conn.commit()
conn.close()

print("All tables created and initialized.")
