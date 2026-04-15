import sqlite3

conn = sqlite3.connect("students.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name TEXT,
    marks INTEGER
)
""")

conn.execute("DELETE FROM students")

data = [
    ("Ali", 85),
    ("Sara", 92),
    ("John", 70),
    ("Aman", 60),
    ("Zoya", 88)
]

conn.executemany("INSERT INTO students (name, marks) VALUES (?, ?)", data)

conn.commit()
conn.close()

print("Database ready!")
