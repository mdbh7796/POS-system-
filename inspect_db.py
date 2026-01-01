import sqlite3
import logging
from security import SecurityManager

def inspect_db():
    conn = sqlite3.connect('data/pos_system.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.execute("SELECT * FROM users WHERE username='admin'")
    user = cursor.fetchone()
    conn.close()
    
    if user:
        print("User Data:")
        for key in user.keys():
            print(f"  {key}: {user[key]}")
            
        # Verify hash
        sec = SecurityManager()
        is_valid = sec.verify_password(user['password_hash'], "admin123")
        print(f"Hash Verification: {is_valid}")
        
    else:
        print("User 'admin' not found!")

if __name__ == "__main__":
    inspect_db()
