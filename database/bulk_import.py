import pandas as pd
from decimal import Decimal, InvalidOperation

from database.manage_db import connect


REQUIRED_COLUMNS = [
    "student_id",
    "name",
    "semester",
    "subject",
    "marks",
    "attendance"
]


def read_uploaded_file(file):

    if file.name.lower().endswith(".csv"):
        df = pd.read_csv(file, dtype=str, keep_default_na=False)

    elif file.name.lower().endswith(".xlsx"):
        df = pd.read_excel(
            file, engine="openpyxl",
            dtype=str, keep_default_na=False
        )

    else:
        raise ValueError("Upload an Excel or CSV file.")

    df.columns = [
        str(col).strip().lower().replace(" ", "_")
        for col in df.columns
    ]

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing columns: " + ", ".join(missing)
        )

    return df[REQUIRED_COLUMNS]


def positive_integer(value):

    number = Decimal(str(value).strip())

    if (
        not number.is_finite()
        or number != number.to_integral_value()
        or not 1 <= number <= 9223372036854775807
    ):
        raise ValueError("Expected a positive whole number")

    return int(number)


def validate_records(df):

    if df.empty:
        raise ValueError("The uploaded file is empty.")

    records = []
    students = {}
    seen = set()

    for index, row in df.iterrows():

        try:
            student_id = positive_integer(row["student_id"])
            name = str(row["name"]).strip()
            semester = positive_integer(row["semester"])
            subject = " ".join(str(row["subject"]).split())

            marks = float(row["marks"])
            attendance = float(row["attendance"])

            if not name or not subject:
                raise ValueError("Name and subject are required")

            if not (
                0 <= marks <= 100
                and 0 <= attendance <= 100
            ):
                raise ValueError(
                    "Marks and attendance must be between 0 and 100"
                )

            if student_id in students:
                if students[student_id] != (name, semester):
                    raise ValueError(
                        "Conflicting student details"
                    )

            students[student_id] = (name, semester)

            key = (student_id, subject.casefold())

            if key in seen:
                raise ValueError("Duplicate student subject")

            seen.add(key)

            records.append({
                "student_id": student_id,
                "name": name,
                "semester": semester,
                "subject": subject,
                "marks": marks,
                "attendance": attendance
            })

        except (ValueError, InvalidOperation) as error:
            raise ValueError(
                f"Row {index + 2}: {error}"
            ) from error

    return records


def import_records(records, section_id):

    with connect() as conn:

        conn.execute("BEGIN IMMEDIATE")

        section = conn.execute(
            "SELECT section_id FROM sections WHERE section_id = ?",
            (section_id,)
        ).fetchone()

        if not section:
            raise ValueError("Invalid section")

        for record in records:

            student_id = record["student_id"]

            existing = conn.execute("""
                SELECT section_id
                FROM students
                WHERE student_id = ?
            """, (student_id,)).fetchone()

            if existing and existing["section_id"] != section_id:
                raise ValueError(
                    f"Student ID {student_id} is already registered. "
                    "Please use a unique student ID."
                )

        for record in records:

            conn.execute("""
                INSERT INTO students
                (student_id, name, semester, section_id)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(student_id) DO UPDATE SET
                    name = excluded.name,
                    semester = excluded.semester
                WHERE students.section_id = excluded.section_id
            """, (
                record["student_id"],
                record["name"],
                record["semester"],
                section_id
            ))

            existing = conn.execute("""
                SELECT record_id
                FROM performance
                WHERE student_id = ?
                AND subject = ? COLLATE NOCASE
            """, (
                record["student_id"],
                record["subject"]
            )).fetchone()

            if existing:

                conn.execute("""
                    UPDATE performance
                    SET marks = ?, attendance = ?
                    WHERE record_id = ?
                """, (
                    record["marks"],
                    record["attendance"],
                    existing["record_id"]
                ))

            else:

                conn.execute("""
                    INSERT INTO performance
                    (student_id, subject, marks, attendance)
                    VALUES (?, ?, ?, ?)
                """, (
                    record["student_id"],
                    record["subject"],
                    record["marks"],
                    record["attendance"]
                ))

    return len(records)


if __name__ == "__main__":
    print("Section-wise bulk import module ready")