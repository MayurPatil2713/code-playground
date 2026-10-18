
from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_db_connection


username = input("Enter admin username: ").strip()

if not username:
    print("Username cannot be empty.")
    raise SystemExit

password = getpass("Enter admin password: ")
confirm_password = getpass("Confirm admin password: ")

if len(password) < 8:
    print("Password must contain at least 8 characters.")
    raise SystemExit

if password != confirm_password:
    print("Passwords do not match.")
    raise SystemExit

connection = get_db_connection()

try:
    connection.execute(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (?, ?, 'admin')
        """,
        (username, generate_password_hash(password))
    )
    connection.commit()
    print("Admin account created successfully.")

except Exception as error:
    connection.rollback()
    print("Could not create admin account:", error)

finally:
    connection.close()
