
from backend.database.connection import get_db
from sqlalchemy import text

db = next(get_db())
try:
    result = db.execute(text("SELECT username FROM users"))
    users = result.fetchall()
    print("Existing users:")
    for u in users:
        print(f"Username: {u[0]}")
        
    if not users:
        print("No users found.")
except Exception as e:
    print(f"Error: {e}")
