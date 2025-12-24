import sqlite3

def get_connection():
    return sqlite3.connect("smartqueue.db")

def delete_customer(token):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM CustomerHistory WHERE token=?", (token,))
    conn.commit()
    conn.close()
    print(f"Customer with token {token} deleted successfully.")

if __name__ == "__main__":
    # Example: delete one customer by token
    token_to_delete = input("Enter customer token to delete: ")
    delete_customer(token_to_delete)
