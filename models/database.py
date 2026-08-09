"""
DatabaseManager Class - Handles all SQLite persistence.
Uses OOP encapsulation for database operations.
"""

import sqlite3
import json
from typing import List, Optional, Dict, Any
from pathlib import Path
from collections import Counter
from .complaint import Complaint


class DatabaseManager:
    """Responsible for creating, reading, updating and deleting complaints."""

    def __init__(self, db_path: str = "data/civic_complaints.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Create tables if they do not exist."""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS complaints (
                    complaint_id TEXT PRIMARY KEY,
                    description TEXT NOT NULL,
                    location TEXT,
                    category TEXT,
                    priority TEXT,
                    status TEXT,
                    assigned_department TEXT,
                    ai_output TEXT,
                    date TEXT,
                    citizen_name TEXT
                )
            """)
            conn.commit()

    def add_complaint(self, complaint: Complaint) -> bool:
        """Insert a new complaint into the database."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO complaints (
                        complaint_id, description, location, category,
                        priority, status, assigned_department,
                        ai_output, date, citizen_name
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    complaint.complaint_id,
                    complaint.description,
                    complaint.location,
                    complaint.category,
                    complaint.priority,
                    complaint.status,
                    complaint.assigned_department,
                    json.dumps(complaint.ai_output),
                    complaint.date,
                    complaint.citizen_name
                ))
                conn.commit()
            return True
        except Exception as e:
            print(f"Database error (add): {e}")
            return False

    def get_all_complaints(self) -> List[Complaint]:
        """Retrieve all complaints ordered by date (newest first)."""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM complaints ORDER BY date DESC"
            ).fetchall()
        return [self._row_to_complaint(row) for row in rows]

    def get_complaint_by_id(self, complaint_id: str) -> Optional[Complaint]:
        """Fetch a single complaint by ID."""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM complaints WHERE complaint_id = ?",
                (complaint_id,)
            ).fetchone()
        return self._row_to_complaint(row) if row else None

    def update_complaint(self, complaint: Complaint) -> bool:
        """Update an existing complaint."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    UPDATE complaints SET
                        description = ?, location = ?, category = ?,
                        priority = ?, status = ?, assigned_department = ?,
                        ai_output = ?, citizen_name = ?
                    WHERE complaint_id = ?
                """, (
                    complaint.description,
                    complaint.location,
                    complaint.category,
                    complaint.priority,
                    complaint.status,
                    complaint.assigned_department,
                    json.dumps(complaint.ai_output),
                    complaint.citizen_name,
                    complaint.complaint_id
                ))
                conn.commit()
            return True
        except Exception as e:
            print(f"Database error (update): {e}")
            return False

    def filter_complaints(
        self,
        category: Optional[str] = None,
        priority: Optional[str] = None,
        status: Optional[str] = None,
        search_text: Optional[str] = None
    ) -> List[Complaint]:
        """Filter complaints by multiple criteria."""
        query = "SELECT * FROM complaints WHERE 1=1"
        params = []

        if category and category != "All":
            query += " AND category = ?"
            params.append(category)
        if priority and priority != "All":
            query += " AND priority = ?"
            params.append(priority)
        if status and status != "All":
            query += " AND status = ?"
            params.append(status)
        if search_text:
            query += " AND (description LIKE ? OR location LIKE ? OR complaint_id LIKE ?)"
            like = f"%{search_text}%"
            params.extend([like, like, like])

        query += " ORDER BY date DESC"

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._row_to_complaint(row) for row in rows]

    def get_stats(self) -> Dict[str, Any]:
        """Calculate basic statistics for the dashboard."""
        complaints = self.get_all_complaints()
        if not complaints:
            return {
                "total": 0,
                "by_category": {},
                "by_priority": {},
                "by_status": {},
                "recent": []
            }

        by_category = Counter(c.category for c in complaints)
        by_priority = Counter(c.priority for c in complaints)
        by_status = Counter(c.status for c in complaints)

        return {
            "total": len(complaints),
            "by_category": dict(by_category),
            "by_priority": dict(by_priority),
            "by_status": dict(by_status),
            "recent": [c.to_dict() for c in complaints[:5]]
        }

    def _row_to_complaint(self, row: sqlite3.Row) -> Complaint:
        """Convert database row to Complaint object."""
        ai_out = {}
        if row["ai_output"]:
            try:
                ai_out = json.loads(row["ai_output"])
            except Exception:
                ai_out = {}
        return Complaint(
            description=row["description"],
            location=row["location"] or "",
            category=row["category"],
            priority=row["priority"],
            status=row["status"],
            assigned_department=row["assigned_department"],
            ai_output=ai_out,
            complaint_id=row["complaint_id"],
            date=row["date"],
            citizen_name=row["citizen_name"] or "Anonymous"
        )
