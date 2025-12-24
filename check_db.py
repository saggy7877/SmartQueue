import sqlite3

conn = sqlite3.connect("smartqueue.db")
cursor = conn.cursor()

print("Customer History:")
for row in cursor.execute("SELECT * FROM CustomerHistory"):
    print(row)

conn.close()
