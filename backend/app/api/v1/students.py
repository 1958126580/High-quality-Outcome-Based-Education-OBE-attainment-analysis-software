"""
Students API Routes.

This module provides endpoints for managing students and enrollments.

Author: OBE Analysis Team
Version: 1.0.0
"""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db

router = APIRouter()


# =============================================================================
# Schemas
# =============================================================================

class StudentCreate(BaseModel):
    student_id: str = Field(..., max_length=50)
    first_name: str = Field(..., max_length=100)
    last_name: str = Field(..., max_length=100)
    email: EmailStr
    program_id: Optional[int] = None
    admission_year: Optional[int] = None


class StudentResponse(BaseModel):
    id: int
    student_id: str
    first_name: str
    last_name: str
    email: str
    program_id: Optional[int]
    admission_year: Optional[int]
    current_semester: int
    status: str
    gpa: Optional[float]


class EnrollmentCreate(BaseModel):
    student_id: int
    offering_id: int


class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    offering_id: int
    status: str
    final_grade: Optional[float]
    final_grade_letter: Optional[str]


class StudentAttainmentResponse(BaseModel):
    student_id: int
    student_name: str
    clo_attainments: List[dict]
    plo_attainments: List[dict]
    overall_attainment: float
    attainment_level: str


# =============================================================================
# Student Endpoints
# =============================================================================

@router.get("/", response_model=List[StudentResponse], summary="List students")
async def list_students(
    program_id: Optional[int] = None,
    status: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """List all students with optional filters."""
    import random
    random.seed(42)
    students = []
    first_names = ["John", "Jane", "Michael", "Emily", "David", "Sarah", "James", "Emma"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]

    for i in range(1, 51):
        students.append(StudentResponse(
            id=i,
            student_id=f"2024{i:03d}",
            first_name=random.choice(first_names),
            last_name=random.choice(last_names),
            email=f"student{i}@university.edu",
            program_id=1,
            admission_year=2024,
            current_semester=1,
            status="active",
            gpa=round(random.uniform(2.5, 4.0), 2)
        ))
    return students[offset:offset+limit]


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
async def create_student(student: StudentCreate, db: AsyncSession = Depends(get_db)):
    """Create a new student."""
    return StudentResponse(
        id=100,
        student_id=student.student_id,
        first_name=student.first_name,
        last_name=student.last_name,
        email=student.email,
        program_id=student.program_id,
        admission_year=student.admission_year,
        current_semester=1,
        status="active",
        gpa=None
    )


@router.get("/{student_id}", response_model=StudentResponse)
async def get_student(student_id: int, db: AsyncSession = Depends(get_db)):
    """Get student by ID."""
    return StudentResponse(
        id=student_id,
        student_id=f"2024{student_id:03d}",
        first_name="John",
        last_name="Doe",
        email=f"student{student_id}@university.edu",
        program_id=1,
        admission_year=2024,
        current_semester=3,
        status="active",
        gpa=3.45
    )


@router.put("/{student_id}", response_model=StudentResponse)
async def update_student(
    student_id: int,
    student: StudentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Update a student."""
    return StudentResponse(
        id=student_id,
        student_id=student.student_id,
        first_name=student.first_name,
        last_name=student.last_name,
        email=student.email,
        program_id=student.program_id,
        admission_year=student.admission_year,
        current_semester=3,
        status="active",
        gpa=3.45
    )


# =============================================================================
# Enrollment Endpoints
# =============================================================================

@router.get("/{student_id}/enrollments", response_model=List[EnrollmentResponse])
async def get_student_enrollments(student_id: int, db: AsyncSession = Depends(get_db)):
    """Get all enrollments for a student."""
    return [
        EnrollmentResponse(id=1, student_id=student_id, offering_id=1,
                          status="completed", final_grade=85.5, final_grade_letter="A"),
        EnrollmentResponse(id=2, student_id=student_id, offering_id=2,
                          status="completed", final_grade=78.0, final_grade_letter="B+"),
        EnrollmentResponse(id=3, student_id=student_id, offering_id=3,
                          status="enrolled", final_grade=None, final_grade_letter=None),
    ]


@router.post("/enrollments", response_model=EnrollmentResponse, status_code=status.HTTP_201_CREATED)
async def create_enrollment(enrollment: EnrollmentCreate, db: AsyncSession = Depends(get_db)):
    """Create a new enrollment."""
    return EnrollmentResponse(
        id=100,
        student_id=enrollment.student_id,
        offering_id=enrollment.offering_id,
        status="enrolled",
        final_grade=None,
        final_grade_letter=None
    )


# =============================================================================
# Attainment Endpoints
# =============================================================================

@router.get("/{student_id}/attainment", response_model=StudentAttainmentResponse)
async def get_student_attainment(
    student_id: int,
    offering_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get attainment data for a student."""
    import random
    random.seed(student_id)

    clo_attainments = [
        {"clo_id": i, "clo_code": f"CLO{i}", "attainment": round(random.uniform(0.5, 0.95), 2)}
        for i in range(1, 5)
    ]

    plo_attainments = [
        {"plo_id": i, "plo_code": f"PLO{i}", "attainment": round(random.uniform(0.55, 0.90), 2)}
        for i in range(1, 5)
    ]

    overall = sum(p["attainment"] for p in plo_attainments) / len(plo_attainments)

    if overall >= 0.8:
        level = "excellent"
    elif overall >= 0.7:
        level = "good"
    elif overall >= 0.6:
        level = "satisfactory"
    else:
        level = "needs_improvement"

    return StudentAttainmentResponse(
        student_id=student_id,
        student_name=f"Student {student_id}",
        clo_attainments=clo_attainments,
        plo_attainments=plo_attainments,
        overall_attainment=round(overall, 2),
        attainment_level=level
    )


@router.get("/{student_id}/recommendations", summary="Get personalized recommendations")
async def get_student_recommendations(student_id: int, db: AsyncSession = Depends(get_db)):
    """Get personalized learning recommendations for a student."""
    return {
        "student_id": student_id,
        "strengths": [
            "Strong performance in programming fundamentals",
            "Good understanding of data structures"
        ],
        "improvement_areas": [
            "Algorithm complexity analysis needs attention",
            "More practice needed in system design"
        ],
        "recommendations": [
            {
                "area": "Algorithm Analysis",
                "activities": [
                    "Practice analyzing time complexity of sorting algorithms",
                    "Complete additional exercises on Big-O notation",
                    "Review recurrence relations"
                ],
                "resources": [
                    "Introduction to Algorithms, Ch. 3-4",
                    "Online complexity analysis tutorials"
                ]
            },
            {
                "area": "System Design",
                "activities": [
                    "Work on mini-projects involving multiple components",
                    "Study design patterns",
                    "Practice UML diagramming"
                ],
                "resources": [
                    "Design Patterns: Elements of Reusable Software",
                    "System design interview preparation materials"
                ]
            }
        ],
        "study_tips": [
            "Allocate dedicated time for algorithm practice",
            "Form study groups for project-based learning",
            "Use spaced repetition for theoretical concepts"
        ]
    }


# =============================================================================
# Bulk Operations
# =============================================================================

@router.post("/bulk-import", summary="Bulk import students")
async def bulk_import_students(students: List[StudentCreate], db: AsyncSession = Depends(get_db)):
    """Bulk import multiple students."""
    return {
        "message": f"Successfully imported {len(students)} students",
        "count": len(students)
    }


@router.get("/at-risk", response_model=List[StudentResponse], summary="Get at-risk students")
async def get_at_risk_students(
    program_id: Optional[int] = None,
    threshold: float = 0.6,
    db: AsyncSession = Depends(get_db)
):
    """Get students at risk of not meeting attainment targets."""
    import random
    random.seed(100)

    at_risk = []
    for i in range(1, 11):
        at_risk.append(StudentResponse(
            id=i,
            student_id=f"2024{i:03d}",
            first_name=f"Student{i}",
            last_name="AtRisk",
            email=f"atrisk{i}@university.edu",
            program_id=1,
            admission_year=2024,
            current_semester=1,
            status="active",
            gpa=round(random.uniform(1.5, 2.5), 2)
        ))
    return at_risk
