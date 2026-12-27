from database.manage_db import connect


def setup_sections():

    with connect() as conn:

        conn.execute("BEGIN IMMEDIATE")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS sections (
                section_id TEXT PRIMARY KEY
            )
        """)

        conn.executemany(
            "INSERT OR IGNORE INTO sections VALUES (?)",
            [("A",), ("B",), ("C",)]
        )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS teachers (
                username TEXT PRIMARY KEY COLLATE NOCASE,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                section_id TEXT NOT NULL,
                FOREIGN KEY (section_id)
                    REFERENCES sections(section_id)
            )
        """)

        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(students)"
            )
        ]

        if "section_id" not in columns:

            conn.execute("""
                ALTER TABLE students
                ADD COLUMN section_id TEXT
                REFERENCES sections(section_id)
            """)

            conn.execute("""
                UPDATE students
                SET section_id = 'A'
            """)

        rows = conn.execute("""
            SELECT sections.section_id,
                   COUNT(students.student_id) AS total
            FROM sections
            LEFT JOIN students
                ON sections.section_id = students.section_id
            GROUP BY sections.section_id
            ORDER BY sections.section_id
        """).fetchall()

        print("Sections created successfully")

        for row in rows:
            print(
                f"Section {row['section_id']}: "
                f"{row['total']} students"
            )


if __name__ == "__main__":
    setup_sections()