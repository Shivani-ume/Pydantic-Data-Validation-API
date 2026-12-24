
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr, ConfigDict, field_validator
from typing import Literal
from re import fullmatch

app = FastAPI(
    title="Student Registration API",
    description="API with rigorous Pydantic validation",
    version="1.0"
)

# Pydantic validation schema
class StudentInput(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    name: str = Field(
        min_length=2,
        max_length=50,
        description="Student full name"
    )

    age: int = Field(ge=16, le=100)

    email: EmailStr

    phone: str = Field(
        pattern=r"^[6-9][0-9]{9}$",
        description="10-digit Indian mobile number"
    )

    course: Literal["BSc", "BCom", "BA", "BCA"]

    marks: float = Field(ge=0, le=100)

    # Custom name validation
    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if not fullmatch(r"[A-Za-z ]+", value):
            raise ValueError(
                "Name must contain only letters and spaces"
            )
        return value


# Store registered students in memory
students = []


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Student Registration API is running"
    }


# Register a new student
@app.post(
    "/students",
    status_code=status.HTTP_201_CREATED
)
def register_student(student: StudentInput):

    # Check duplicate email
    for existing in students:
        if existing["email"] == str(student.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A student with this email is already registered"
            )

    student_data = student.model_dump()

    student_data["email"] = str(student.email)

    students.append(student_data)

    return {
        "message": "Student registered successfully",
        "student": student_data
    }


# Get all registered students
@app.get("/students")
def get_students():

    return {
        "total_students": len(students),
        "students": students
    }


# Get a student by email
@app.get("/students/{email}")
def get_student(email: str):

    for student in students:
        if student["email"] == email:
            return {
                "student": student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


# Delete a student by email
@app.delete("/students/{email}")
def delete_student(email: str):

    for student in students:
        if student["email"] == email:
            students.remove(student)

            return {
                "message": "Student deleted successfully"
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )
