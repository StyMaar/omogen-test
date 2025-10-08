# job_matcher/db_manager.py

import sqlite3
from typing import Dict, Optional, List
from datetime import datetime
import os


class DatabaseManager:
    def __init__(self, db_path: str = "database.db"):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        try:
            # Job features table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS job_requirements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_description TEXT NOT NULL,
                    job_requirements TEXT NOT NULL
                )
            """)
            conn.commit()
        except Exception as e:
            raise RuntimeError(
                "Failed to create the job_requirements table in the database"
            )
        finally:
            conn.close()

    def save_job_requirements(self, job_description: str, requirements: str) -> int:
        # note: requirements is a JSON string containing all requirements
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO job_requirements 
                (job_description, job_requirements)
                VALUES (?, ?)
            """,
                (
                    job_description,
                    requirements,
                ),
            )
            new_id = cursor.lastrowid
            conn.commit()
            return new_id
        except Exception as e:
            raise RuntimeError("Failed to save job requirements to database")
        finally:
            conn.close()

    def get_job_requirements_by_id(self, job_id: int) -> str:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT job_requirements
            FROM job_requirements WHERE id = ?
        """,
            (job_id,),
        )
        row = cursor.fetchone()
        conn.close()
        if row:
            return row[0]
        raise RuntimeError("Failed to load job requirements from database")
