import sqlite3
import hashlib
import threading
from typing import Optional, Dict

class UserStore:
    _instance = None
    _lock = threading.Lock()

    def __init__(self, db_path: str = "users.db"):
        self.db_path = db_path
        self._init_db()

    @classmethod
    def get_instance(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = cls()
        return cls._instance

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    email TEXT PRIMARY KEY,
                    first_name TEXT,
                    last_name TEXT,
                    organization TEXT,
                    password_hash TEXT
                )
            """)
            conn.commit()

    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def create_user(self, user_data: dict) -> bool:
        """Create a new user. Returns False if user already exists."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (email, first_name, last_name, organization, password_hash) VALUES (?, ?, ?, ?, ?)",
                    (
                        user_data["email"],
                        user_data["first_name"],
                        user_data["last_name"],
                        user_data["organization"],
                        self._hash_password(user_data["password"])
                    )
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def verify_user(self, email: str, password: str) -> Optional[dict]:
        """Verify credentials and return user info if valid."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = cursor.fetchone()
            
            if user and user["password_hash"] == self._hash_password(password):
                return dict(user)
        return None
