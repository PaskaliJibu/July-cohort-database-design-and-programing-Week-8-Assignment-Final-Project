
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import databases, sqlalchemy
import os
from datetime import date

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

database = databases.Database(DATABASE_URL)
metadata = sqlalchemy.MetaData()

students = sqlalchemy.Table(
    "students", metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("first_name", sqlalchemy.String, nullable=False),
    sqlalchemy.Column("last_name", sqlalchemy.String, nullable=False),
    sqlalchemy.Column("email", sqlalchemy.String, nullable=False, unique=True),
    sqlalchemy.Column("enrollment_date", sqlalchemy.Date, nullable=True)
)

courses = sqlalchemy.Table(
    "courses", metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True),
    sqlalchemy.Column("title", sqlalchemy.String, nullable=False),
    sqlalchemy.Column("description", sqlalchemy.Text, nullable=True),
    sqlalchemy.Column("credits", sqlalchemy.Integer, default=3)
)

enrollments = sqlalchemy.Table(
    "enrollments", metadata,
    sqlalchemy.Column("student_id", sqlalchemy.Integer, sqlalchemy.ForeignKey("students.id", ondelete='CASCADE')),
    sqlalchemy.Column("course_id", sqlalchemy.Integer, sqlalchemy.ForeignKey("courses.id", ondelete='CASCADE')),
    sqlalchemy.Column("enrolled_on", sqlalchemy.Date, default=date.today),
    sqlalchemy.PrimaryKeyConstraint('student_id', 'course_id')
)

engine = sqlalchemy.create_engine(DATABASE_URL, connect_args={'check_same_thread': False} if DATABASE_URL.startswith("sqlite") else {})
metadata.create_all(engine)

app = FastAPI(title='Students-Courses CRUD API')

class StudentIn(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    enrollment_date: Optional[date] = None

class StudentOut(StudentIn):
    id: int

class CourseIn(BaseModel):
    title: str
    description: Optional[str] = None
    credits: Optional[int] = 3

class CourseOut(CourseIn):
    id: int

class EnrollPayload(BaseModel):
    student_id: int
    course_id: int

@app.on_event("startup")
async def startup():
    await database.connect()

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()

# Students CRUD
@app.post("/students", response_model=StudentOut)
async def create_student(s: StudentIn):
    query = students.insert().values(first_name=s.first_name, last_name=s.last_name, email=s.email, enrollment_date=s.enrollment_date)
    try:
        last_id = await database.execute(query)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {**s.dict(), "id": last_id}

@app.get("/students", response_model=List[StudentOut])
async def list_students():
    query = students.select()
    return await database.fetch_all(query)

@app.get("/students/{student_id}", response_model=StudentOut)
async def get_student(student_id: int):
    query = students.select().where(students.c.id == student_id)
    student = await database.fetch_one(query)
    if not student:
        raise HTTPException(404, "Student not found")
    return student

@app.put("/students/{student_id}", response_model=StudentOut)
async def update_student(student_id: int, s: StudentIn):
    query = students.update().where(students.c.id == student_id).values(**s.dict())
    await database.execute(query)
    return {**s.dict(), "id": student_id}

@app.delete("/students/{student_id}")
async def delete_student(student_id: int):
    query = students.delete().where(students.c.id == student_id)
    await database.execute(query)
    return {"detail": "Deleted"}

# Courses CRUD
@app.post("/courses", response_model=CourseOut)
async def create_course(c: CourseIn):
    query = courses.insert().values(title=c.title, description=c.description, credits=c.credits)
    last_id = await database.execute(query)
    return {**c.dict(), "id": last_id}

@app.get("/courses", response_model=List[CourseOut])
async def list_courses():
    query = courses.select()
    return await database.fetch_all(query)

@app.get("/courses/{course_id}", response_model=CourseOut)
async def get_course(course_id: int):
    query = courses.select().where(courses.c.id == course_id)
    course = await database.fetch_one(query)
    if not course:
        raise HTTPException(404, "Course not found")
    return course

@app.put("/courses/{course_id}", response_model=CourseOut)
async def update_course(course_id: int, c: CourseIn):
    query = courses.update().where(courses.c.id == course_id).values(**c.dict())
    await database.execute(query)
    return {**c.dict(), "id": course_id}

@app.delete("/courses/{course_id}")
async def delete_course(course_id: int):
    query = courses.delete().where(courses.c.id == course_id)
    await database.execute(query)
    return {"detail": "Deleted"}

# Enroll / Unenroll
@app.post("/enroll")
async def enroll(payload: EnrollPayload):
    # check existence
    s = await database.fetch_one(students.select().where(students.c.id == payload.student_id))
    c = await database.fetch_one(courses.select().where(courses.c.id == payload.course_id))
    if not s or not c:
        raise HTTPException(404, "Student or Course not found")
    # insert
    try:
        await database.execute(enrollments.insert().values(student_id=payload.student_id, course_id=payload.course_id))
    except Exception as e:
        raise HTTPException(400, str(e))
    return {"detail": "Enrolled"}

@app.post("/unenroll")
async def unenroll(payload: EnrollPayload):
    await database.execute(enrollments.delete().where((enrollments.c.student_id==payload.student_id) & (enrollments.c.course_id==payload.course_id)))
    return {"detail": "Unenrolled"}

# Extras: list courses for a student and students for a course
@app.get("/students/{student_id}/courses")
async def courses_for_student(student_id: int):
    query = sqlalchemy.select([courses]).select_from(enrollments.join(courses)).where(enrollments.c.student_id==student_id)
    rows = await database.fetch_all(query)
    return rows

@app.get("/courses/{course_id}/students")
async def students_for_course(course_id: int):
    query = sqlalchemy.select([students]).select_from(enrollments.join(students)).where(enrollments.c.course_id==course_id)
    rows = await database.fetch_all(query)
    return rows
