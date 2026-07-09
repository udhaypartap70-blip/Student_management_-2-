"""
database.py
Handles all SQLite database operations for the Student Management
Analytics System: student records, marks records, and analytics queries.
"""

import sqlite3
import os
import random
from datetime import datetime, timedelta

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database")
DB_PATH = os.path.join(DB_DIR, "students.db")


class Database:
    def __init__(self, db_path=None):
        self.db_path = db_path or DB_PATH
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    # ------------------------------------------------------------------
    # Schema
    # ------------------------------------------------------------------
    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_number TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                course TEXT NOT NULL,
                semester INTEGER,
                email TEXT,
                phone TEXT,
                attendance REAL DEFAULT 0,
                join_date TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS marks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                marks_obtained REAL NOT NULL,
                max_marks REAL NOT NULL,
                exam_type TEXT,
                date_recorded TEXT,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            )
        """)
        self.conn.commit()

    # ------------------------------------------------------------------
    # Student CRUD
    # ------------------------------------------------------------------
    def add_student(self, roll_number, name, course, semester, email, phone, attendance):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO students (roll_number, name, course, semester, email, phone, attendance, join_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (roll_number, name, course, semester, email, phone, attendance,
              datetime.now().strftime("%Y-%m-%d")))
        self.conn.commit()
        return cur.lastrowid

    def update_student(self, student_id, roll_number, name, course, semester, email, phone, attendance):
        self.conn.execute("""
            UPDATE students
            SET roll_number = ?, name = ?, course = ?, semester = ?,
                email = ?, phone = ?, attendance = ?
            WHERE id = ?
        """, (roll_number, name, course, semester, email, phone, attendance, student_id))
        self.conn.commit()

    def delete_student(self, student_id):
        self.conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
        self.conn.commit()

    def get_student(self, student_id):
        cur = self.conn.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        return cur.fetchone()

    def get_all_students(self):
        cur = self.conn.execute("SELECT * FROM students ORDER BY name ASC")
        return cur.fetchall()

    def search_students(self, keyword):
        like = f"%{keyword}%"
        cur = self.conn.execute("""
            SELECT * FROM students
            WHERE name LIKE ? OR roll_number LIKE ? OR course LIKE ?
            ORDER BY name ASC
        """, (like, like, like))
        return cur.fetchall()

    def roll_number_exists(self, roll_number, exclude_id=None):
        if exclude_id:
            cur = self.conn.execute(
                "SELECT id FROM students WHERE roll_number = ? AND id != ?",
                (roll_number, exclude_id))
        else:
            cur = self.conn.execute(
                "SELECT id FROM students WHERE roll_number = ?", (roll_number,))
        return cur.fetchone() is not None

    # ------------------------------------------------------------------
    # Marks CRUD
    # ------------------------------------------------------------------
    def add_marks(self, student_id, subject, marks_obtained, max_marks, exam_type):
        self.conn.execute("""
            INSERT INTO marks (student_id, subject, marks_obtained, max_marks, exam_type, date_recorded)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (student_id, subject, marks_obtained, max_marks, exam_type,
              datetime.now().strftime("%Y-%m-%d")))
        self.conn.commit()

    def delete_marks(self, marks_id):
        self.conn.execute("DELETE FROM marks WHERE id = ?", (marks_id,))
        self.conn.commit()

    def get_marks_for_student(self, student_id):
        cur = self.conn.execute("""
            SELECT * FROM marks WHERE student_id = ? ORDER BY date_recorded DESC
        """, (student_id,))
        return cur.fetchall()

    # ------------------------------------------------------------------
    # Analytics
    # ------------------------------------------------------------------
    def get_total_students(self):
        cur = self.conn.execute("SELECT COUNT(*) AS c FROM students")
        return cur.fetchone()["c"]

    def get_average_attendance(self):
        cur = self.conn.execute("SELECT AVG(attendance) AS a FROM students")
        row = cur.fetchone()
        return round(row["a"], 2) if row["a"] is not None else 0.0

    def get_student_performance(self):
        """Returns list of (student_id, name, percentage) for every student
        that has at least one marks record."""
        cur = self.conn.execute("""
            SELECT s.id, s.name,
                   ROUND(SUM(m.marks_obtained) * 100.0 / SUM(m.max_marks), 2) AS percentage
            FROM students s
            JOIN marks m ON m.student_id = s.id
            GROUP BY s.id
            ORDER BY percentage DESC
        """)
        return cur.fetchall()

    def get_overall_average_percentage(self):
        performance = self.get_student_performance()
        if not performance:
            return 0.0
        return round(sum(p["percentage"] for p in performance) / len(performance), 2)

    def get_top_students(self, limit=5):
        return self.get_student_performance()[:limit]

    def get_grade_distribution(self):
        """Buckets every student's overall percentage into A/B/C/D/F."""
        buckets = {"A (85-100)": 0, "B (70-84)": 0, "C (55-69)": 0, "D (40-54)": 0, "F (0-39)": 0}
        for row in self.get_student_performance():
            pct = row["percentage"]
            if pct >= 85:
                buckets["A (85-100)"] += 1
            elif pct >= 70:
                buckets["B (70-84)"] += 1
            elif pct >= 55:
                buckets["C (55-69)"] += 1
            elif pct >= 40:
                buckets["D (40-54)"] += 1
            else:
                buckets["F (0-39)"] += 1
        return buckets

    def get_subject_averages(self):
        cur = self.conn.execute("""
            SELECT subject, ROUND(AVG(marks_obtained * 100.0 / max_marks), 2) AS avg_pct
            FROM marks
            GROUP BY subject
            ORDER BY avg_pct DESC
        """)
        return cur.fetchall()

    def get_course_distribution(self):
        cur = self.conn.execute("""
            SELECT course, COUNT(*) AS count FROM students GROUP BY course ORDER BY count DESC
        """)
        return cur.fetchall()

    def get_attendance_vs_performance(self):
        cur = self.conn.execute("""
            SELECT s.name, s.attendance,
                   ROUND(SUM(m.marks_obtained) * 100.0 / SUM(m.max_marks), 2) AS percentage
            FROM students s
            JOIN marks m ON m.student_id = s.id
            GROUP BY s.id
        """)
        return cur.fetchall()

    # ------------------------------------------------------------------
    # Demo data (useful for a live presentation)
    # ------------------------------------------------------------------
    def seed_sample_data(self):
        if self.get_total_students() > 0:
            return False  # do not overwrite existing data

        courses = ["Computer Science", "Electronics", "Mechanical", "Business Admin"]
        subjects = ["Mathematics", "Programming", "Data Structures", "Communication Skills", "Statistics"]
        names = [
            "Aarav Sharma", "Priya Patel", "Rohan Mehta", "Sneha Reddy", "Karan Singh",
            "Ananya Iyer", "Vikram Rao", "Isha Gupta", "Aditya Nair", "Neha Kapoor",
            "Arjun Verma", "Diya Malhotra", "Yash Joshi", "Kavya Menon", "Rahul Chawla",
        ]

        for i, name in enumerate(names, start=1):
            roll = f"2026CS{i:03d}"
            course = random.choice(courses)
            semester = random.randint(1, 8)
            email = f"{name.split()[0].lower()}.{roll.lower()}@college.edu"
            phone = f"9{random.randint(100000000, 999999999)}"
            attendance = round(random.uniform(60, 99), 1)
            join_date = (datetime.now() - timedelta(days=random.randint(30, 800))).strftime("%Y-%m-%d")

            cur = self.conn.execute("""
                INSERT INTO students (roll_number, name, course, semester, email, phone, attendance, join_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (roll, name, course, semester, email, phone, attendance, join_date))
            student_id = cur.lastrowid

            for subject in subjects:
                max_marks = 100
                obtained = round(random.uniform(30, 98), 1)
                self.conn.execute("""
                    INSERT INTO marks (student_id, subject, marks_obtained, max_marks, exam_type, date_recorded)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (student_id, subject, obtained, max_marks, "Semester Exam",
                      datetime.now().strftime("%Y-%m-%d")))

        self.conn.commit()
        return True

    def close(self):
        self.conn.close()