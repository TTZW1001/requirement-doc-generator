import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_path="app_data.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Config table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        # History table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                project_name TEXT,
                description TEXT,
                tech_stack TEXT,
                style TEXT,
                content TEXT
            )
        ''')
        
        conn.commit()
        conn.close()

    def get_config(self, key, default=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM config WHERE key=?", (key,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else default

    def set_config(self, key, value):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)", (key, value))
        conn.commit()
        conn.close()

    def add_history(self, project_name, description, tech_stack, style, content):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO history (timestamp, project_name, description, tech_stack, style, content)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (timestamp, project_name, description, tech_stack, style, content))
        conn.commit()
        conn.close()

    def get_history(self, limit=100):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM history ORDER BY timestamp DESC LIMIT ?", (limit,))
        results = cursor.fetchall()
        conn.close()
        # Convert to list of dicts for easier usage
        history = []
        for row in results:
            history.append({
                'id': row[0],
                'timestamp': row[1],
                'project_name': row[2],
                'description': row[3],
                'tech_stack': row[4],
                'style': row[5],
                'content': row[6]
            })
        return history

    def clear_history(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history")
        conn.commit()
        conn.close()

