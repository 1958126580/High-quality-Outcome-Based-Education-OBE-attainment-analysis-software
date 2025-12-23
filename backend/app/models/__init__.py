"""
Database Models for OBE Attainment Analysis System.

This module exports all SQLAlchemy ORM models used in the system.
Models are organized by domain:
    - User: Authentication and authorization
    - Academic: Programs, courses, and curriculum
    - Outcome: Learning outcomes at all levels
    - Assessment: Student performance data
    - Analysis: Analysis tasks and results

Author: OBE Analysis Team
Version: 1.0.0
"""

from app.models.user import User
from app.models.academic import (
    Department,
    Program,
    Course,
    CourseOffering,
    Semester,
)
from app.models.outcome import (
    GraduateAttribute,
    ProgramLearningOutcome,
    CourseLearningOutcome,
    PLOGAMapping,
    CLOPLOMapping,
)
from app.models.assessment import (
    AssessmentType,
    Assessment,
    AssessmentComponent,
    AssessmentCLOMapping,
    Student,
    Enrollment,
    StudentScore,
)
from app.models.analysis import (
    AnalysisTask,
    AnalysisResult,
    AttainmentRecord,
    ImprovementPlan,
)

__all__ = [
    # User models
    "User",
    # Academic models
    "Department",
    "Program",
    "Course",
    "CourseOffering",
    "Semester",
    # Outcome models
    "GraduateAttribute",
    "ProgramLearningOutcome",
    "CourseLearningOutcome",
    "PLOGAMapping",
    "CLOPLOMapping",
    # Assessment models
    "AssessmentType",
    "Assessment",
    "AssessmentComponent",
    "AssessmentCLOMapping",
    "Student",
    "Enrollment",
    "StudentScore",
    # Analysis models
    "AnalysisTask",
    "AnalysisResult",
    "AttainmentRecord",
    "ImprovementPlan",
]
