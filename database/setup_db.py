from database.manage_db import connect
from database.section_setup import setup_sections


def setup_database():

    with connect() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                semester INTEGER
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS performance (
                record_id INTEGER PRIMARY KEY,
                student_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                marks REAL NOT NULL,
                attendance REAL NOT NULL,
                FOREIGN KEY (student_id)
                REFERENCES students(student_id)
            )
        """)

    setup_sections()

    print("Database initialized successfully")


if __name__ == "__main__":
    setup_database()