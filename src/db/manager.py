import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_path="fortune_cookie.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # 프로필 테이블 생성
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    gender TEXT,
                    birth_date TEXT NOT NULL, -- YYYY-MM-DD
                    birth_time TEXT,          -- HH:MM
                    is_solar INTEGER DEFAULT 1, -- 1: 양력, 0: 음력 (sajupy 연동용)
                    birthplace TEXT,
                    memo TEXT
                )
            """)
            # 리포트 캐시 테이블 (옵션)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    profile_id INTEGER,
                    report_type TEXT, -- generic, yearly, monthly, daily, compatibility
                    content_json TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (profile_id) REFERENCES profiles (id)
                )
            """)
            conn.commit()

    def add_profile(self, name, birth_date, birth_time, gender="N/A", is_solar=1, birthplace="", memo=""):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO profiles (name, birth_date, birth_time, gender, is_solar, birthplace, memo)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (name, birth_date, birth_time, gender, is_solar, birthplace, memo))
            conn.commit()
            return cursor.lastrowid

    def get_all_profiles(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM profiles")
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def delete_profile(self, profile_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
            conn.commit()

    def update_profile(self, profile_id, name, birth_date, birth_time, gender="N/A", is_solar=1, birthplace="", memo=""):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE profiles 
                SET name=?, birth_date=?, birth_time=?, gender=?, is_solar=?, birthplace=?, memo=?
                WHERE id=?
            """, (name, birth_date, birth_time, gender, is_solar, birthplace, memo, profile_id))
            conn.commit()
