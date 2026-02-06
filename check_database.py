import sqlite3
import os

# Check if the database has the proper structure
db_path = "C:\\Users\\Dell 3470\\OneDrive\\Desktop\\Phase-3 Chatbot\\backend\\todo_app.db"
print(f"Checking database at: {db_path}")

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Check tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print(f"Tables in database: {tables}")

    # Check users table
    try:
        cursor.execute("SELECT * FROM user LIMIT 5;")
        users = cursor.fetchall()
        print(f"Sample users: {users}")
    except sqlite3.OperationalError as e:
        print(f"Error querying user table: {e}")

    # Check tasks table
    try:
        cursor.execute("SELECT * FROM task LIMIT 5;")
        tasks = cursor.fetchall()
        print(f"Sample tasks: {tasks}")
    except sqlite3.OperationalError as e:
        print(f"Error querying task table: {e}")

    conn.close()
else:
    print("Database file does not exist!")