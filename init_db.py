import sqlite3
from datetime import date

conn = sqlite3.connect("app.db")
c = conn.cursor()

# Create tables
c.execute("""CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    enrollment_date DATE
)""")

c.execute("""CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    credits INTEGER DEFAULT 3
)""")

c.execute("""CREATE TABLE IF NOT EXISTS enrollments (
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    enrolled_on DATE DEFAULT (DATE('now')),
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
)""")

# Seed sample data
students = [
    ('Alice','Mwangi','alice@example.com','2023-01-10'),
    ('Bob','Njoroge','bob@example.com','2023-02-15'),
    ('Clara','Otieno','clara@example.com','2024-03-05')
]
courses = [
    ('Intro to Databases','Basics of relational databases',3),
    ('Web Development','Building web apps with Python',4),
    ('Machine Learning','Intro to ML concepts',3)
]

c.executemany("INSERT OR IGNORE INTO students (first_name,last_name,email,enrollment_date) VALUES (?,?,?,?)", students)
c.executemany("INSERT OR IGNORE INTO courses (title,description,credits) VALUES (?,?,?)", courses)

# Enroll Alice in course 1 and 2
c.execute("INSERT OR IGNORE INTO enrollments (student_id, course_id) VALUES (1,1)")
c.execute("INSERT OR IGNORE INTO enrollments (student_id, course_id) VALUES (1,2)")
c.execute("INSERT OR IGNORE INTO enrollments (student_id, course_id) VALUES (2,1)")

conn.commit()
conn.close()
print('Initialized app.db with sample data.')
