import sqlite3

conn = sqlite3.connect("database/students.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM students")

print("Student Records:")

for row in cursor.fetchall():
    print(row)

cursor.execute("SELECT * FROM performance")

print("\nPerformance Records:")

for row in cursor.fetchall():
    print(row)

conn.close()