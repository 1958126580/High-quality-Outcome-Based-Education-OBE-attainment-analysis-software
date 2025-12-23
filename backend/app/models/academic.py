"""
Academic Models for OBE Attainment Analysis System.

This module defines models for academic structure including:
    - Departments: Academic organizational units
    - Programs: Degree programs (e.g., BS Computer Science)
    - Courses: Individual courses within programs
    - Semesters: Academic time periods
    - Course Offerings: Specific course instances per semester

These models form the foundation of the curriculum structure
that learning outcomes are mapped to.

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
    from app.models.outcome import CourseLearningOutcome, ProgramLearningOutcome
    from app.models.assessment import Assessment, Enrollment
    from app.models.user import User


class DegreeLevel(str, Enum):
    """
    Enumeration of academic degree levels.

    Used to classify programs by their academic level,
    which affects the expected learning outcomes and
    assessment complexity.
    """
    ASSOCIATE = "associate"
    BACHELOR = "bachelor"
    MASTER = "master"
    DOCTORATE = "doctorate"
    CERTIFICATE = "certificate"
    DIPLOMA = "diploma"


class CourseType(str, Enum):
    """
    Enumeration of course types.

    Different course types may have different assessment
    methods and learning outcome expectations.
    """
    THEORY = "theory"
    LAB = "lab"
    PROJECT = "project"
    SEMINAR = "seminar"
    INTERNSHIP = "internship"
    THESIS = "thesis"
    COMBINED = "combined"


class SemesterType(str, Enum):
    """
    Enumeration of semester types.

    Represents different academic periods within a year.
    """
    FALL = "fall"
    SPRING = "spring"
    SUMMER = "summer"
    WINTER = "winter"


class Department(Base):
    """
    Department model representing academic organizational units.

    Departments are the top-level organizational structure that
    contain programs and are responsible for curriculum management.

    Attributes:
        id: Primary key identifier
        code: Short unique code (e.g., "CS", "EE")
        name: Full department name
        description: Detailed description of the department
        head_id: User ID of department head
        is_active: Whether the department is currently active
        created_at: Record creation timestamp
        updated_at: Last modification timestamp

    Relationships:
        programs: Programs offered by this department
        head: User who is the department head

    Example:
        >>> dept = Department(
        ...     code="CS",
        ...     name="Computer Science",
        ...     description="Department of Computer Science and Engineering"
        ... )
    """

    __tablename__ = "departments"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Department Information
    code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        index=True,
        nullable=False,
        comment="Short unique department code"
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Full department name"
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Detailed description"
    )

    # Management
    head_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="Department head user ID"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Whether department is active"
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
    programs: Mapped[List["Program"]] = relationship(
        "Program",
        back_populates="department",
        lazy="selectin"
    )
    head: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[head_id],
        lazy="joined"
    )


class Program(Base):
    """
    Program model representing academic degree programs.

    A program represents a complete degree offering (e.g., BS in
    Computer Science) with its own set of Program Learning Outcomes
    and Graduate Attributes.

    Attributes:
        id: Primary key identifier
        code: Unique program code (e.g., "BSCS")
        name: Full program name
        degree_level: Academic level (bachelor, master, etc.)
        department_id: Parent department ID
        total_credits: Total credit hours required
        duration_years: Normal program duration
        description: Program description
        mission: Program mission statement
        vision: Program vision statement
        accreditation_body: Accreditation organization
        is_active: Whether program is currently offered

    Relationships:
        department: Parent department
        courses: Courses in this program
        plos: Program Learning Outcomes

    Example:
        >>> program = Program(
        ...     code="BSCS",
        ...     name="Bachelor of Science in Computer Science",
        ...     degree_level=DegreeLevel.BACHELOR,
        ...     total_credits=130
        ... )
    """

    __tablename__ = "programs"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Program Information
    code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        index=True,
        nullable=False,
        comment="Unique program code"
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Full program name"
    )
    degree_level: Mapped[DegreeLevel] = mapped_column(
        SQLEnum(DegreeLevel),
        nullable=False,
        comment="Academic degree level"
    )

    # Department Association
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent department ID"
    )

    # Academic Details
    total_credits: Mapped[int] = mapped_column(
        Integer,
        default=120,
        nullable=False,
        comment="Total credit hours required"
    )
    duration_years: Mapped[int] = mapped_column(
        Integer,
        default=4,
        nullable=False,
        comment="Normal program duration in years"
    )

    # Descriptions
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Program description"
    )
    mission: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Program mission statement"
    )
    vision: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Program vision statement"
    )

    # Accreditation
    accreditation_body: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Accreditation organization (e.g., ABET)"
    )
    accreditation_status: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        comment="Current accreditation status"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Whether program is offered"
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
    department: Mapped["Department"] = relationship(
        "Department",
        back_populates="programs",
        lazy="joined"
    )
    courses: Mapped[List["Course"]] = relationship(
        "Course",
        back_populates="program",
        lazy="selectin"
    )
    plos: Mapped[List["ProgramLearningOutcome"]] = relationship(
        "ProgramLearningOutcome",
        back_populates="program",
        lazy="selectin"
    )


class Course(Base):
    """
    Course model representing individual courses in the curriculum.

    Courses are the fundamental units of instruction, each with
    their own Course Learning Outcomes (CLOs) that map to
    Program Learning Outcomes.

    Attributes:
        id: Primary key identifier
        code: Unique course code (e.g., "CS101")
        name: Full course name
        program_id: Parent program ID
        credits: Credit hours for the course
        course_type: Type of course (theory, lab, etc.)
        semester_number: Recommended semester in program
        prerequisites: Prerequisite course IDs (JSON)
        syllabus: Course syllabus content
        is_core: Whether this is a core/required course

    Relationships:
        program: Parent program
        clos: Course Learning Outcomes
        offerings: Course offerings per semester

    Example:
        >>> course = Course(
        ...     code="CS101",
        ...     name="Introduction to Programming",
        ...     credits=3,
        ...     course_type=CourseType.COMBINED
        ... )
    """

    __tablename__ = "courses"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Course Information
    code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        index=True,
        nullable=False,
        comment="Unique course code"
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Full course name"
    )

    # Program Association
    program_id: Mapped[int] = mapped_column(
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent program ID"
    )

    # Academic Details
    credits: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="Credit hours"
    )
    lecture_hours: Mapped[int] = mapped_column(
        Integer,
        default=3,
        nullable=False,
        comment="Lecture hours per week"
    )
    lab_hours: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Lab hours per week"
    )
    course_type: Mapped[CourseType] = mapped_column(
        SQLEnum(CourseType),
        default=CourseType.THEORY,
        nullable=False,
        comment="Course type"
    )
    semester_number: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
        comment="Recommended semester"
    )

    # Content
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Course description"
    )
    objectives: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Course objectives"
    )
    syllabus: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Course syllabus"
    )
    textbooks: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Recommended textbooks"
    )

    # Classification
    is_core: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is core/required course"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is currently offered"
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
    program: Mapped["Program"] = relationship(
        "Program",
        back_populates="courses",
        lazy="joined"
    )
    clos: Mapped[List["CourseLearningOutcome"]] = relationship(
        "CourseLearningOutcome",
        back_populates="course",
        lazy="selectin"
    )
    offerings: Mapped[List["CourseOffering"]] = relationship(
        "CourseOffering",
        back_populates="course",
        lazy="selectin"
    )


class Semester(Base):
    """
    Semester model representing academic time periods.

    Semesters define the time boundaries for course offerings
    and are used to organize academic records chronologically.

    Attributes:
        id: Primary key identifier
        name: Semester name (e.g., "Fall 2024")
        semester_type: Type of semester (fall, spring, etc.)
        year: Academic year
        start_date: Semester start date
        end_date: Semester end date
        is_current: Whether this is the current semester

    Example:
        >>> semester = Semester(
        ...     name="Fall 2024",
        ...     semester_type=SemesterType.FALL,
        ...     year=2024
        ... )
    """

    __tablename__ = "semesters"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Semester Information
    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="Semester display name"
    )
    semester_type: Mapped[SemesterType] = mapped_column(
        SQLEnum(SemesterType),
        nullable=False,
        comment="Type of semester"
    )
    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
        comment="Academic year"
    )

    # Dates
    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Semester start date"
    )
    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        comment="Semester end date"
    )

    # Status
    is_current: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Is current semester"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is active for data entry"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Unique constraint on type + year
    __table_args__ = (
        UniqueConstraint("semester_type", "year", name="uq_semester_type_year"),
    )

    # Relationships
    offerings: Mapped[List["CourseOffering"]] = relationship(
        "CourseOffering",
        back_populates="semester",
        lazy="selectin"
    )


class CourseOffering(Base):
    """
    Course Offering model representing specific course instances.

    A course offering is a specific instance of a course taught
    in a particular semester by a particular instructor. This is
    where actual student enrollments and assessments are recorded.

    Attributes:
        id: Primary key identifier
        course_id: Parent course ID
        semester_id: Semester when offered
        instructor_id: Instructor teaching the course
        section: Section identifier (e.g., "A", "B")
        max_enrollment: Maximum enrollment capacity
        current_enrollment: Current number of students

    Relationships:
        course: Parent course
        semester: Semester of offering
        instructor: Instructor user
        enrollments: Student enrollments
        assessments: Course assessments

    Example:
        >>> offering = CourseOffering(
        ...     course_id=1,
        ...     semester_id=1,
        ...     instructor_id=10,
        ...     section="A"
        ... )
    """

    __tablename__ = "course_offerings"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Foreign Keys
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent course ID"
    )
    semester_id: Mapped[int] = mapped_column(
        ForeignKey("semesters.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Semester ID"
    )
    instructor_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Instructor user ID"
    )

    # Offering Details
    section: Mapped[str] = mapped_column(
        String(10),
        default="A",
        nullable=False,
        comment="Section identifier"
    )
    max_enrollment: Mapped[int] = mapped_column(
        Integer,
        default=50,
        nullable=False,
        comment="Maximum enrollment"
    )
    current_enrollment: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Current enrollment count"
    )

    # Schedule (optional, stored as JSON or text)
    schedule: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Class schedule"
    )
    location: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Classroom location"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is offering active"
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

    # Unique constraint on course + semester + section
    __table_args__ = (
        UniqueConstraint(
            "course_id", "semester_id", "section",
            name="uq_course_semester_section"
        ),
    )

    # Relationships
    course: Mapped["Course"] = relationship(
        "Course",
        back_populates="offerings",
        lazy="joined"
    )
    semester: Mapped["Semester"] = relationship(
        "Semester",
        back_populates="offerings",
        lazy="joined"
    )
    instructor: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[instructor_id],
        lazy="joined"
    )
    enrollments: Mapped[List["Enrollment"]] = relationship(
        "Enrollment",
        back_populates="offering",
        lazy="selectin"
    )
    assessments: Mapped[List["Assessment"]] = relationship(
        "Assessment",
        back_populates="offering",
        lazy="selectin"
    )
