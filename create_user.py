import sys
import getpass
from werkzeug.security import generate_password_hash
from db import get_connection

if len(sys.argv) < 2:
    print("Usage: python create_user.py <email> [role]")
    sys.exit(1)

email = sys.argv[1].strip().lower()
role = sys.argv[2] if len(sys.argv) > 2 else "analyst"

if "@" not in email:
    print("That doesn't look like an email address.")
    sys.exit(1)

password = getpass.getpass("Password (min 8 characters): ")
if len(password) < 8:
    print("Password must be at least 8 characters.")
    sys.exit(1)
if password != getpass.getpass("Repeat password: "):
    print("Passwords do not match.")
    sys.exit(1)

conn = get_connection()
cur = conn.cursor()
try:
    cur.execute(
        "INSERT INTO users (email, password_hash, role) VALUES (%s, %s, %s);",
        (email, generate_password_hash(password), role),
    )
    conn.commit()
    print("Created user", email)
except Exception as e:
    conn.rollback()
    print("Could not create user:", e)
finally:
    cur.close()
    conn.close()
