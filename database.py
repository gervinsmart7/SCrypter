import sqlite3
import hashlib
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS operation_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                operation TEXT,
                input_path TEXT,
                output_path TEXT,
                timestamp TEXT,
                password_hash TEXT
            )
        ''')
        self.conn.commit()

    def add_user(self, username, password):
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        try:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                         (username, password_hash))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def verify_user(self, username, password):
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor = self.conn.cursor()
        cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        result = cursor.fetchone()
        return result and result[0] == password_hash

    def log_operation(self, username, operation, input_path, output_path, password):
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO operation_history 
            (username, operation, input_path, output_path, timestamp, password_hash)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (username, operation, input_path, output_path, timestamp, password_hash))
        self.conn.commit()

    def get_history(self, username):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM operation_history WHERE username = ? ORDER BY timestamp DESC", (username,))
        return cursor.fetchall()

    def close(self):
        self.conn.close()