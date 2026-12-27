import sqlite3
from pathlib import Path
from contextlib import contextmanager


DB_PATH = Path(__file__).parent / "students.db"


@contextmanager
def connect():

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        with conn:
            yield conn
    finally:
        conn.close()


def get_students(section_id):

    with connect() as conn:

        rows = conn.execute("""
            SELECT *
            FROM students
            WHERE section_id = ?
            ORDER BY student_id
        """, (section_id,)).fetchall()

        return [dict(row) for row in rows]


def get_subjects(student_id, section_id):

    with connect() as conn:

        rows = conn.execute("""
            SELECT p.*
            FROM performance p
            JOIN students s
                ON p.student_id = s.student_id
            WHERE p.student_id = ?
            AND s.section_id = ?
        """, (student_id, section_id)).fetchall()

        return [dict(row) for row in rows]


def add_student(student_id, name, semester, section_id):

    if not name.strip():
        raise ValueError("Student name is required")

    with connect() as conn:

        conn.execute("""
            INSERT INTO students
            (student_id, name, semester, section_id)
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            name.strip(),
            semester,
            section_id
        ))


def update_student(student_id, name, semester, section_id):

    if not name.strip():
        raise ValueError("Student name is required")

    with connect() as conn:

        result = conn.execute("""
            UPDATE students
            SET name = ?, semester = ?
            WHERE student_id = ?
            AND section_id = ?
        """, (
            name.strip(),
            semester,
            student_id,
            section_id
        ))

        if result.rowcount == 0:
            raise ValueError("Student not found in your section")


def save_subject(
    student_id,
    subject,
    marks,
    attendance,
    section_id
):

    subject = " ".join(subject.split())

    if not subject:
        raise ValueError("Subject name is required")

    if not (0 <= marks <= 100 and 0 <= attendance <= 100):
        raise ValueError("Values must be between 0 and 100")

    with connect() as conn:

        conn.execute("BEGIN IMMEDIATE")

        student = conn.execute("""
            SELECT student_id
            FROM students
            WHERE student_id = ?
            AND section_id = ?
        """, (student_id, section_id)).fetchone()

        if not student:
            raise ValueError("Student not found in your section")

        existing = conn.execute("""
            SELECT record_id
            FROM performance
            WHERE student_id = ?
            AND subject = ? COLLATE NOCASE
        """, (student_id, subject)).fetchone()

        if existing:

            conn.execute("""
                UPDATE performance
                SET marks = ?, attendance = ?
                WHERE record_id = ?
            """, (
                marks,
                attendance,
                existing["record_id"]
            ))

            return "Subject updated successfully"

        conn.execute("""
            INSERT INTO performance
            (student_id, subject, marks, attendance)
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            subject,
            marks,
            attendance
        ))

        return "Subject added successfully"


if __name__ == "__main__":

    for section in ["A", "B", "C"]:

        students = get_students(section)

        print(
            f"Section {section}: "
            f"{len(students)} students"
        )

    assert get_subjects(1001, "B") == []

    print("Section access test passed")