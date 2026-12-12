import sqlite3

class Database:
    def __init__(self, path="data.db"):
        self.conn = sqlite3.connect(path)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS sessions ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "started_at TEXT, "
            "ended_at TEXT, "
            "total_sec INTEGER, "
            "focused_sec INTEGER, "
            "phone_sec INTEGER, "
            "alerts INTEGER"
            ")"
        )
        self.conn.commit()

    def save_session(self, started_at, ended_at, total_sec, focused_sec, phone_sec, alerts):
        self.conn.execute(
            "INSERT INTO sessions (started_at, ended_at, total_sec, focused_sec, phone_sec, alerts) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (started_at, ended_at, int(total_sec), int(focused_sec), int(phone_sec), int(alerts)),
        )
        self.conn.commit()
        
    def get_sessions(self):
        rows = self.conn.execute(
            "SELECT id, started_at, ended_at, total_sec, focused_sec, phone_sec, alerts "
            "FROM sessions ORDER BY id DESC"
        )
        return rows.fetchall()
    
    def delete_session(self, session_id):
        self.conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
        self.conn.commit()