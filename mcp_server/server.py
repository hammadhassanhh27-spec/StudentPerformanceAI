from mcp.server.fastmcp import FastMCP
from database.manage_db import connect
import sys

mcp = FastMCP("Student Performance Server")

SECTION_ID = None


def student_exists(conn, student_id):

    student = conn.execute(
        """
        SELECT student_id
        FROM students
        WHERE student_id = ?
        AND section_id = ?
        """,
        (student_id, SECTION_ID)
    ).fetchone()

    return student is not None


@mcp.tool()
def get_student(student_id: int) -> dict:
    """Retrieve student details from the assigned section."""

    with connect() as conn:

        student = conn.execute(
            """
            SELECT student_id, name, semester, section_id
            FROM students
            WHERE student_id = ?
            AND section_id = ?
            """,
            (student_id, SECTION_ID)
        ).fetchone()

        if student:
            return dict(student)

    return {"error": "Student not found in your section"}


@mcp.tool()
def get_performance(student_id: int) -> dict:
    """Retrieve student marks and attendance."""

    with connect() as conn:

        if not student_exists(conn, student_id):
            return {"error": "Student not found in your section"}

        records = conn.execute(
            """
            SELECT p.subject, p.marks, p.attendance
            FROM performance p
            JOIN students s
            ON p.student_id = s.student_id
            WHERE s.student_id = ?
            AND s.section_id = ?
            """,
            (student_id, SECTION_ID)
        ).fetchall()

        return {
            "student_id": student_id,
            "performance": [
                dict(row) for row in records
            ]
        }


@mcp.tool()
def calculate_statistics(student_id: int) -> dict:
    """Calculate statistics for the assigned section."""

    with connect() as conn:

        if not student_exists(conn, student_id):
            return {"error": "Student not found in your section"}

        result = conn.execute(
            """
            SELECT
                AVG(p.marks) AS average_marks,
                AVG(p.attendance) AS average_attendance,
                COUNT(*) AS total_subjects
            FROM performance p
            JOIN students s
            ON p.student_id = s.student_id
            WHERE s.student_id = ?
            AND s.section_id = ?
            """,
            (student_id, SECTION_ID)
        ).fetchone()

        if result["total_subjects"] == 0:
            return {"error": "No performance records found"}

        return {
            "student_id": student_id,
            "average_marks": round(result["average_marks"], 2),
            "average_attendance": round(result["average_attendance"], 2),
            "total_subjects": result["total_subjects"]
        }


if __name__ == "__main__":

    if len(sys.argv) != 2:
        raise SystemExit("Section ID is required")

    SECTION_ID = sys.argv[1].strip().upper()

    with connect() as conn:

        section = conn.execute(
            """
            SELECT section_id
            FROM sections
            WHERE section_id = ?
            """,
            (SECTION_ID,)
        ).fetchone()

        if not section:
            raise SystemExit("Invalid section")

    mcp.run(transport="stdio")