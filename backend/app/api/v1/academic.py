"""
Academic Management API Routes.

This module provides endpoints for managing academic entities:
- Departments
- Programs
- Courses
- Semesters
- Course Offerings

Author: OBE Analysis Team
Version: 1.0.0
"""

from typing import List, Optional
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db

router = APIRouter()


# =============================================================================
# Schemas
# =============================================================================

class DepartmentCreate(BaseModel):
    code: str = Field(..., max_length=20)
    name: str = Field(..., max_length=255)
    description: Optional[str] = None


class DepartmentResponse(BaseModel):
    id: int
    code: str
    name: str
    description: Optional[str]
    is_active: bool
    created_at: datetime


class ProgramCreate(BaseModel):
    code: str = Field(..., max_length=20)
    name: str = Field(..., max_length=255)
    department_id: int
    degree_level: str
    total_credits: int = 120
    duration_years: int = 4


class ProgramResponse(BaseModel):
    id: int
    code: str
    name: str
    department_id: int
    degree_level: str
    total_credits: int
    duration_years: int
    is_active: bool


class CourseCreate(BaseModel):
    code: str = Field(..., max_length=20)
    name: str = Field(..., max_length=255)
    program_id: int
    credits: int
    course_type: str = "theory"
    semester_number: int = 1


class CourseResponse(BaseModel):
    id: int
    code: str
    name: str
    program_id: int
    credits: int
    course_type: str
    semester_number: int
    is_active: bool


class SemesterCreate(BaseModel):
    name: str = Field(..., max_length=50)
    semester_type: str
    year: int
    start_date: date
    end_date: date


class SemesterResponse(BaseModel):
    id: int
    name: str
    semester_type: str
    year: int
    start_date: date
    end_date: date
    is_current: bool


class CourseOfferingCreate(BaseModel):
    course_id: int
    semester_id: int
    instructor_id: Optional[int] = None
    section: str = "A"
    max_enrollment: int = 50


class CourseOfferingResponse(BaseModel):
    id: int
    course_id: int
    semester_id: int
    instructor_id: Optional[int]
    section: str
    max_enrollment: int
    current_enrollment: int
    is_active: bool


# =============================================================================
# Department Endpoints
# =============================================================================

@router.get("/departments", response_model=List[DepartmentResponse], summary="List departments")
async def list_departments(db: AsyncSession = Depends(get_db)):
    """List all departments."""
    return [
        DepartmentResponse(
            id=1, code="CS", name="Computer Science",
            description="Department of Computer Science and Engineering",
            is_active=True, created_at=datetime.utcnow()
        ),
        DepartmentResponse(
            id=2, code="EE", name="Electrical Engineering",
            description="Department of Electrical Engineering",
            is_active=True, created_at=datetime.utcnow()
        )
    ]


@router.post("/departments", response_model=DepartmentResponse, status_code=status.HTTP_201_CREATED)
async def create_department(dept: DepartmentCreate, db: AsyncSession = Depends(get_db)):
    """Create a new department."""
    return DepartmentResponse(
        id=3, code=dept.code, name=dept.name, description=dept.description,
        is_active=True, created_at=datetime.utcnow()
    )


# =============================================================================
# Program Endpoints
# =============================================================================

@router.get("/programs", response_model=List[ProgramResponse], summary="List programs")
async def list_programs(department_id: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    """List all programs."""
    return [
        ProgramResponse(
            id=1, code="BSCS", name="Bachelor of Science in Computer Science",
            department_id=1, degree_level="bachelor", total_credits=130,
            duration_years=4, is_active=True
        )
    ]


@router.post("/programs", response_model=ProgramResponse, status_code=status.HTTP_201_CREATED)
async def create_program(program: ProgramCreate, db: AsyncSession = Depends(get_db)):
    """Create a new program."""
    return ProgramResponse(
        id=2, code=program.code, name=program.name, department_id=program.department_id,
        degree_level=program.degree_level, total_credits=program.total_credits,
        duration_years=program.duration_years, is_active=True
    )


@router.get("/programs/{program_id}", response_model=ProgramResponse)
async def get_program(program_id: int, db: AsyncSession = Depends(get_db)):
    """Get program by ID."""
    return ProgramResponse(
        id=program_id, code="BSCS", name="Bachelor of Science in Computer Science",
        department_id=1, degree_level="bachelor", total_credits=130,
        duration_years=4, is_active=True
    )


# =============================================================================
# Course Endpoints
# =============================================================================

@router.get("/courses", response_model=List[CourseResponse], summary="List courses")
async def list_courses(program_id: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    """List all courses."""
    return [
        CourseResponse(id=1, code="CS101", name="Introduction to Programming",
                      program_id=1, credits=3, course_type="combined", semester_number=1, is_active=True),
        CourseResponse(id=2, code="CS201", name="Data Structures",
                      program_id=1, credits=3, course_type="combined", semester_number=3, is_active=True),
        CourseResponse(id=3, code="CS301", name="Algorithms",
                      program_id=1, credits=3, course_type="theory", semester_number=5, is_active=True),
    ]


@router.post("/courses", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(course: CourseCreate, db: AsyncSession = Depends(get_db)):
    """Create a new course."""
    return CourseResponse(
        id=4, code=course.code, name=course.name, program_id=course.program_id,
        credits=course.credits, course_type=course.course_type,
        semester_number=course.semester_number, is_active=True
    )


# =============================================================================
# Semester Endpoints
# =============================================================================

@router.get("/semesters", response_model=List[SemesterResponse], summary="List semesters")
async def list_semesters(year: Optional[int] = None, db: AsyncSession = Depends(get_db)):
    """List all semesters."""
    return [
        SemesterResponse(id=1, name="Fall 2024", semester_type="fall", year=2024,
                        start_date=date(2024, 8, 26), end_date=date(2024, 12, 15), is_current=True),
        SemesterResponse(id=2, name="Spring 2024", semester_type="spring", year=2024,
                        start_date=date(2024, 1, 15), end_date=date(2024, 5, 10), is_current=False),
    ]


@router.post("/semesters", response_model=SemesterResponse, status_code=status.HTTP_201_CREATED)
async def create_semester(semester: SemesterCreate, db: AsyncSession = Depends(get_db)):
    """Create a new semester."""
    return SemesterResponse(
        id=3, name=semester.name, semester_type=semester.semester_type, year=semester.year,
        start_date=semester.start_date, end_date=semester.end_date, is_current=False
    )


# =============================================================================
# Course Offering Endpoints
# =============================================================================

@router.get("/offerings", response_model=List[CourseOfferingResponse], summary="List course offerings")
async def list_offerings(
    semester_id: Optional[int] = None,
    course_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all course offerings."""
    return [
        CourseOfferingResponse(id=1, course_id=1, semester_id=1, instructor_id=1,
                              section="A", max_enrollment=50, current_enrollment=45, is_active=True),
        CourseOfferingResponse(id=2, course_id=2, semester_id=1, instructor_id=2,
                              section="A", max_enrollment=40, current_enrollment=38, is_active=True),
    ]


@router.post("/offerings", response_model=CourseOfferingResponse, status_code=status.HTTP_201_CREATED)
async def create_offering(offering: CourseOfferingCreate, db: AsyncSession = Depends(get_db)):
    """Create a new course offering."""
    return CourseOfferingResponse(
        id=3, course_id=offering.course_id, semester_id=offering.semester_id,
        instructor_id=offering.instructor_id, section=offering.section,
        max_enrollment=offering.max_enrollment, current_enrollment=0, is_active=True
    )
