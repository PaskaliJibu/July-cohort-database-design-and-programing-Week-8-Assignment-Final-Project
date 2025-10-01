# Students-Courses CRUD App (FastAPI)

## Overview
This is a simple CRUD application built with **FastAPI** that manages **Students**, **Courses**, and **Enrollments** (many-to-many). It uses **SQLite** via SQLAlchemy for storage. This project fulfills Question 2 of the assignment (CRUD Application with FastAPI).

## Features
- CRUD for Students
- CRUD for Courses
- Enroll/Unenroll students in courses
- OpenAPI docs available at `/docs`

## Files
- `main.py` - FastAPI application and all endpoints
- `init_db.py` - (optional) creates `app.db` and seeds sample data
- `requirements.txt` - Python dependencies
- `schema.sql` - SQL statements to create the tables (for MySQL if you prefer)
- `README.md` - this file

## Quickstart (local)
1. Create a venv and install requirements:
```bash
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. Initialize the database (optional but recommended):
```bash
python init_db.py
```

3. Run the app:
```bash
uvicorn main:app --reload
```

4. Open your browser:
- API docs (interactive): http://127.0.0.1:8000/docs
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json

## Endpoints (summary)
- `GET /students` - list students
- `POST /students` - create student
- `GET /students/{id}` - get student by id
- `PUT /students/{id}` - update student
- `DELETE /students/{id}` - delete student

- `GET /courses` - list courses
- `POST /courses` - create course
- `GET /courses/{id}` - get course
- `PUT /courses/{id}` - update course
- `DELETE /courses/{id}` - delete course

- `POST /enroll` - enroll a student in a course
- `POST /unenroll` - unenroll a student from a course

The app also returns course lists for students and student lists for courses where relevant.

## Notes for Grading
- This repo contains everything needed to run the CRUD app locally.
- If you need a MySQL version, use `schema.sql` to create tables and adjust `DATABASE_URL` in `main.py`.
- Deadline: Wednesday, 25th September 2025 (ensure you submit the GitHub repo link).

