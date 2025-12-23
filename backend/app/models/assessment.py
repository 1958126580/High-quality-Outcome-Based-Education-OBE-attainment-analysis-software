"""
Assessment Models for OBE Attainment Analysis System.

This module defines models for student assessments and scores:
    - AssessmentType: Classification of assessment methods
    - Assessment: Course assessments (exams, assignments, etc.)
    - AssessmentComponent: Individual questions or sections
    - Student: Student records
    - Enrollment: Course enrollments
    - StudentScore: Individual student scores

These models capture the raw data needed for calculating
Course Learning Outcome attainment.

Author: OBE Analysis Team
Version: 1.0.0
"""

from datetime import date, datetime
from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.academic import CourseOffering
    from app.models.outcome import CourseLearningOutcome


class AssessmentCategory(str, Enum):
    """
    Categories of assessment methods.

    Different categories serve different purposes in the
    OBE assessment framework:
        - FORMATIVE: Ongoing assessment during learning
        - SUMMATIVE: Final assessment of learning
        - DIAGNOSTIC: Initial assessment of knowledge
        - AUTHENTIC: Real-world task assessment
    """
    FORMATIVE = "formative"
    SUMMATIVE = "summative"
    DIAGNOSTIC = "diagnostic"
    AUTHENTIC = "authentic"


class AssessmentMethod(str, Enum):
    """
    Specific assessment methods used in courses.

    Each method has different characteristics and is
    suitable for assessing different learning outcomes.
    """
    FINAL_EXAM = "final_exam"
    MIDTERM = "midterm"
    QUIZ = "quiz"
    ASSIGNMENT = "assignment"
    PROJECT = "project"
    LAB_REPORT = "lab_report"
    PRESENTATION = "presentation"
    PARTICIPATION = "participation"
    PEER_REVIEW = "peer_review"
    PORTFOLIO = "portfolio"
    CASE_STUDY = "case_study"
    INTERNSHIP = "internship"
    ENTERPRISE_EVAL = "enterprise_evaluation"
    OTHER = "other"


class AssessmentType(Base):
    """
    Assessment Type model for categorizing assessments.

    This model defines the types of assessments available
    in the system, with default weights and configurations.

    Attributes:
        id: Primary key identifier
        code: Short type code
        name: Display name
        category: Assessment category
        method: Assessment method
        default_weight: Default weight in course grade
        description: Type description

    Example:
        >>> atype = AssessmentType(
        ...     code="FINAL",
        ...     name="Final Examination",
        ...     category=AssessmentCategory.SUMMATIVE,
        ...     method=AssessmentMethod.FINAL_EXAM,
        ...     default_weight=0.4
        ... )
    """

    __tablename__ = "assessment_types"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Type Information
    code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        comment="Short type code"
    )
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Display name"
    )
    category: Mapped[AssessmentCategory] = mapped_column(
        SQLEnum(AssessmentCategory),
        default=AssessmentCategory.FORMATIVE,
        nullable=False,
        comment="Assessment category"
    )
    method: Mapped[AssessmentMethod] = mapped_column(
        SQLEnum(AssessmentMethod),
        default=AssessmentMethod.OTHER,
        nullable=False,
        comment="Assessment method"
    )

    # Configuration
    default_weight: Mapped[float] = mapped_column(
        Float,
        default=0.1,
        nullable=False,
        comment="Default weight (0-1)"
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Type description"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is active"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    assessments: Mapped[List["Assessment"]] = relationship(
        "Assessment",
        back_populates="assessment_type",
        lazy="selectin"
    )


class Assessment(Base):
    """
    Assessment model representing course assessments.

    An assessment is a specific evaluation activity within
    a course offering (e.g., "Midterm Exam Fall 2024").

    Attributes:
        id: Primary key identifier
        name: Assessment name
        offering_id: Course offering ID
        type_id: Assessment type ID
        max_score: Maximum possible score
        weight: Weight in final grade
        due_date: Due date for submission
        description: Assessment description

    Relationships:
        offering: Course offering
        assessment_type: Type of assessment
        components: Assessment components/questions
        clo_mappings: CLO mappings

    Example:
        >>> assessment = Assessment(
        ...     name="Midterm Examination",
        ...     offering_id=1,
        ...     type_id=2,
        ...     max_score=100,
        ...     weight=0.2
        ... )
    """

    __tablename__ = "assessments"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Assessment Information
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Assessment name"
    )
    offering_id: Mapped[int] = mapped_column(
        ForeignKey("course_offerings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Course offering ID"
    )
    type_id: Mapped[int] = mapped_column(
        ForeignKey("assessment_types.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Assessment type ID"
    )

    # Scoring Configuration
    max_score: Mapped[float] = mapped_column(
        Float,
        default=100.0,
        nullable=False,
        comment="Maximum possible score"
    )
    passing_score: Mapped[float] = mapped_column(
        Float,
        default=60.0,
        nullable=False,
        comment="Minimum passing score"
    )
    weight: Mapped[float] = mapped_column(
        Float,
        default=0.1,
        nullable=False,
        comment="Weight in final grade (0-1)"
    )

    # Scheduling
    due_date: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True,
        comment="Due date"
    )
    administered_date: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True,
        comment="Date administered"
    )

    # Content
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Assessment description"
    )
    instructions: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Instructions for students"
    )
    rubric: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Grading rubric"
    )

    # Status
    is_published: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Is published to students"
    )
    is_graded: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Has been fully graded"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is active"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationships
    offering: Mapped["CourseOffering"] = relationship(
        "CourseOffering",
        back_populates="assessments",
        lazy="joined"
    )
    assessment_type: Mapped["AssessmentType"] = relationship(
        "AssessmentType",
        back_populates="assessments",
        lazy="joined"
    )
    components: Mapped[List["AssessmentComponent"]] = relationship(
        "AssessmentComponent",
        back_populates="assessment",
        lazy="selectin"
    )
    clo_mappings: Mapped[List["AssessmentCLOMapping"]] = relationship(
        "AssessmentCLOMapping",
        back_populates="assessment",
        lazy="selectin"
    )
    scores: Mapped[List["StudentScore"]] = relationship(
        "StudentScore",
        back_populates="assessment",
        lazy="selectin"
    )


class AssessmentComponent(Base):
    """
    Assessment Component model for individual questions or sections.

    Components allow fine-grained mapping of assessment parts
    to specific CLOs for more accurate attainment calculation.

    Attributes:
        id: Primary key identifier
        assessment_id: Parent assessment ID
        name: Component name (e.g., "Question 1")
        max_score: Maximum score for component
        clo_id: Direct CLO mapping (optional)

    Example:
        >>> component = AssessmentComponent(
        ...     assessment_id=1,
        ...     name="Question 1: Algorithm Design",
        ...     max_score=20,
        ...     clo_id=1
        ... )
    """

    __tablename__ = "assessment_components"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Component Information
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent assessment ID"
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Component name"
    )
    order_index: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Display order"
    )

    # Scoring
    max_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Maximum score"
    )

    # CLO Mapping (optional direct mapping)
    clo_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("course_learning_outcomes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Direct CLO mapping"
    )

    # Content
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Component description"
    )
    rubric: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Component-specific rubric"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    assessment: Mapped["Assessment"] = relationship(
        "Assessment",
        back_populates="components",
        lazy="joined"
    )
    clo: Mapped[Optional["CourseLearningOutcome"]] = relationship(
        "CourseLearningOutcome",
        lazy="joined"
    )
    scores: Mapped[List["StudentScore"]] = relationship(
        "StudentScore",
        back_populates="component",
        lazy="selectin"
    )


class AssessmentCLOMapping(Base):
    """
    Mapping between Assessments and Course Learning Outcomes.

    This defines which CLOs are assessed by each assessment,
    with weights indicating the contribution to CLO assessment.

    Attributes:
        id: Primary key identifier
        assessment_id: Assessment ID
        clo_id: CLO ID
        weight: Contribution weight

    Example:
        >>> mapping = AssessmentCLOMapping(
        ...     assessment_id=1,
        ...     clo_id=1,
        ...     weight=0.5
        ... )
    """

    __tablename__ = "assessment_clo_mappings"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Foreign Keys
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Assessment ID"
    )
    clo_id: Mapped[int] = mapped_column(
        ForeignKey("course_learning_outcomes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="CLO ID"
    )

    # Mapping Details
    weight: Mapped[float] = mapped_column(
        Float,
        default=1.0,
        nullable=False,
        comment="Contribution weight (0-1)"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Unique constraint
    __table_args__ = (
        UniqueConstraint("assessment_id", "clo_id", name="uq_assessment_clo_mapping"),
    )

    # Relationships
    assessment: Mapped["Assessment"] = relationship(
        "Assessment",
        back_populates="clo_mappings",
        lazy="joined"
    )
    clo: Mapped["CourseLearningOutcome"] = relationship(
        "CourseLearningOutcome",
        back_populates="assessment_mappings",
        lazy="joined"
    )


class Student(Base):
    """
    Student model for student records.

    Students are separate from users as they represent
    academic records that may span multiple years.

    Attributes:
        id: Primary key identifier
        student_id: Official student ID number
        user_id: Associated user account (optional)
        first_name: First name
        last_name: Last name
        email: Email address
        program_id: Enrolled program ID
        admission_year: Year of admission
        status: Enrollment status

    Relationships:
        user: Associated user account
        enrollments: Course enrollments

    Example:
        >>> student = Student(
        ...     student_id="2024001",
        ...     first_name="John",
        ...     last_name="Doe",
        ...     email="john.doe@university.edu"
        ... )
    """

    __tablename__ = "students"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Student Information
    student_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
        comment="Official student ID"
    )
    user_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        unique=True,
        comment="Associated user account"
    )

    # Personal Information
    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="First name"
    )
    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Last name"
    )
    email: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
        comment="Email address"
    )

    # Academic Information
    program_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("programs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Enrolled program"
    )
    admission_year: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Year of admission"
    )
    expected_graduation: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Expected graduation year"
    )
    current_semester: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Current semester number"
    )

    # Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False,
        comment="Status: active, graduated, withdrawn, suspended"
    )
    gpa: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Current GPA"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationships
    enrollments: Mapped[List["Enrollment"]] = relationship(
        "Enrollment",
        back_populates="student",
        lazy="selectin"
    )

    @property
    def full_name(self) -> str:
        """Get student's full name."""
        return f"{self.first_name} {self.last_name}"


class Enrollment(Base):
    """
    Enrollment model linking students to course offerings.

    Enrollments track student participation in specific
    course offerings and their overall course grades.

    Attributes:
        id: Primary key identifier
        student_id: Student ID
        offering_id: Course offering ID
        status: Enrollment status
        final_grade: Final course grade
        final_grade_letter: Letter grade

    Relationships:
        student: Enrolled student
        offering: Course offering
        scores: Student scores

    Example:
        >>> enrollment = Enrollment(
        ...     student_id=1,
        ...     offering_id=1,
        ...     status="enrolled"
        ... )
    """

    __tablename__ = "enrollments"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Foreign Keys
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Student ID"
    )
    offering_id: Mapped[int] = mapped_column(
        ForeignKey("course_offerings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Course offering ID"
    )

    # Enrollment Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="enrolled",
        nullable=False,
        comment="Status: enrolled, completed, dropped, withdrawn"
    )
    enrollment_date: Mapped[date] = mapped_column(
        Date,
        default=date.today,
        nullable=False,
        comment="Enrollment date"
    )

    # Final Grades
    final_grade: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Final numeric grade"
    )
    final_grade_letter: Mapped[Optional[str]] = mapped_column(
        String(5),
        nullable=True,
        comment="Final letter grade"
    )
    grade_points: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Grade points earned"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Unique constraint
    __table_args__ = (
        UniqueConstraint("student_id", "offering_id", name="uq_student_offering"),
    )

    # Relationships
    student: Mapped["Student"] = relationship(
        "Student",
        back_populates="enrollments",
        lazy="joined"
    )
    offering: Mapped["CourseOffering"] = relationship(
        "CourseOffering",
        back_populates="enrollments",
        lazy="joined"
    )
    scores: Mapped[List["StudentScore"]] = relationship(
        "StudentScore",
        back_populates="enrollment",
        lazy="selectin"
    )


class StudentScore(Base):
    """
    Student Score model for individual assessment scores.

    This model stores the raw score data that is used
    to calculate CLO attainment.

    Attributes:
        id: Primary key identifier
        enrollment_id: Enrollment ID
        assessment_id: Assessment ID
        component_id: Component ID (optional)
        score: Achieved score
        feedback: Instructor feedback

    Relationships:
        enrollment: Student enrollment
        assessment: Assessment
        component: Assessment component (optional)

    Example:
        >>> score = StudentScore(
        ...     enrollment_id=1,
        ...     assessment_id=1,
        ...     score=85.0,
        ...     feedback="Good work on algorithm design"
        ... )
    """

    __tablename__ = "student_scores"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Foreign Keys
    enrollment_id: Mapped[int] = mapped_column(
        ForeignKey("enrollments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Enrollment ID"
    )
    assessment_id: Mapped[int] = mapped_column(
        ForeignKey("assessments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Assessment ID"
    )
    component_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("assessment_components.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
        comment="Component ID (for question-level scores)"
    )

    # Score Data
    score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Achieved score"
    )
    percentage: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Score as percentage"
    )

    # Feedback
    feedback: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Instructor feedback"
    )
    llm_analysis: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="LLM-generated analysis"
    )

    # Status
    is_late: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Was submitted late"
    )
    is_excused: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Is excused from assessment"
    )

    # Timestamps
    submitted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Submission timestamp"
    )
    graded_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Grading timestamp"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Unique constraint (one score per enrollment+assessment+component)
    __table_args__ = (
        UniqueConstraint(
            "enrollment_id", "assessment_id", "component_id",
            name="uq_enrollment_assessment_component"
        ),
    )

    # Relationships
    enrollment: Mapped["Enrollment"] = relationship(
        "Enrollment",
        back_populates="scores",
        lazy="joined"
    )
    assessment: Mapped["Assessment"] = relationship(
        "Assessment",
        back_populates="scores",
        lazy="joined"
    )
    component: Mapped[Optional["AssessmentComponent"]] = relationship(
        "AssessmentComponent",
        back_populates="scores",
        lazy="joined"
    )
