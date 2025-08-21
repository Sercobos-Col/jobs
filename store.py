import sqlite3, pandas as pd, json, time
from pathlib import Path

class JobStore:
    def __init__(self, db_path: str = "jobbot.sqlite"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS applied_jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                provider TEXT,
                job_id TEXT,
                title TEXT,
                company TEXT,
                location TEXT,
                url TEXT,
                status TEXT,
                notes TEXT,
                created_at REAL
            )
        """)
        conn.commit()
        conn.close()

    def already_applied(self, provider: str, job_id: str) -> bool:
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM applied_jobs WHERE provider=? AND job_id=? LIMIT 1", (provider, job_id))
        row = cur.fetchone()
        conn.close()
        return row is not None

    def upsert_application(self, provider: str, job_id: str, title: str, company: str, location: str, url: str, status: str, notes: str = ""):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO applied_jobs(provider, job_id, title, company, location, url, status, notes, created_at)
            VALUES(?,?,?,?,?,?,?,?,?)
        """, (provider, job_id, title, company, location, url, status, notes, time.time()))
        conn.commit()
        conn.close()

    def list_applied_df(self) -> pd.DataFrame:
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT provider, job_id, title, company, location, url, status, datetime(created_at, 'unixepoch') as created_at FROM applied_jobs ORDER BY created_at DESC", conn)
        conn.close()
        return df