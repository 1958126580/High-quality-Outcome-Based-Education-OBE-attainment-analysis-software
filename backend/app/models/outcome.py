"""
Learning Outcome Models for OBE Attainment Analysis System.

This module defines the hierarchical structure of learning outcomes:
    - Graduate Attributes (GA): Institution-level outcomes
    - Program Learning Outcomes (PLO): Program-specific outcomes
    - Course Learning Outcomes (CLO): Course-specific outcomes

The mapping relationships between these levels enable the calculation
of attainment from the course level up to graduate attributes.

OBE Hierarchy:
    GA (Graduate Attributes)
    └── PLO (Program Learning Outcomes)
        └── CLO (Course Learning Outcomes)
            └── Assessment Components

Author: OBE Analysis Team
Version: 1.0.0
"""

from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import (
    Boolean,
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
    from app.models.academic import Course, Program
    from app.models.assessment import AssessmentCLOMapping


class BloomLevel(str, Enum):
    """
    Bloom's Taxonomy Cognitive Levels.

    Bloom's Taxonomy provides a framework for categorizing educational
    objectives based on cognitive complexity. Higher levels indicate
    more complex cognitive skills.

    Levels (from lowest to highest):
        - REMEMBER: Recall facts and basic concepts
        - UNDERSTAND: Explain ideas or concepts
        - APPLY: Use information in new situations
        - ANALYZE: Draw connections among ideas
        - EVALUATE: Justify a decision or action
        - CREATE: Produce new or original work
    """
    REMEMBER = "remember"
    UNDERSTAND = "understand"
    APPLY = "apply"
    ANALYZE = "analyze"
    EVALUATE = "evaluate"
    CREATE = "create"


class OutcomeDomain(str, Enum):
    """
    Learning Outcome Domains based on educational theory.

    Outcomes can be classified into different domains:
        - COGNITIVE: Knowledge and intellectual skills
        - AFFECTIVE: Attitudes, values, and dispositions
        - PSYCHOMOTOR: Physical and motor skills
    """
    COGNITIVE = "cognitive"
    AFFECTIVE = "affective"
    PSYCHOMOTOR = "psychomotor"


class GraduateAttribute(Base):
    """
    Graduate Attribute model (Institution-level outcomes).

    Graduate Attributes represent the high-level competencies that
    all graduates of an institution should possess. These are often
    aligned with accreditation requirements (e.g., ABET criteria).

    Typical Graduate Attributes (Engineering):
        1. Engineering Knowledge
        2. Problem Analysis
        3. Design/Development of Solutions
        4. Investigation
        5. Modern Tool Usage
        6. Engineer and Society
        7. Environment and Sustainability
        8. Ethics
        9. Individual and Team Work
        10. Communication
        11. Project Management and Finance
        12. Life-long Learning

    Attributes:
        id: Primary key identifier
        code: Short code (e.g., "GA1", "GA2")
        name: Attribute name
        description: Detailed description
        order_index: Display order

    Relationships:
        plo_mappings: PLO to GA mappings

    Example:
        >>> ga = GraduateAttribute(
        ...     code="GA1",
        ...     name="Engineering Knowledge",
        ...     description="Apply knowledge of mathematics..."
        ... )
    """

    __tablename__ = "graduate_attributes"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Attribute Information
    code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        index=True,
        nullable=False,
        comment="Short attribute code"
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Attribute name"
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Detailed description"
    )

    # Classification
    domain: Mapped[OutcomeDomain] = mapped_column(
        SQLEnum(OutcomeDomain),
        default=OutcomeDomain.COGNITIVE,
        nullable=False,
        comment="Outcome domain"
    )
    order_index: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Display order"
    )

    # Accreditation Reference
    accreditation_criterion: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="Related accreditation criterion"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is currently active"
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
    plo_mappings: Mapped[List["PLOGAMapping"]] = relationship(
        "PLOGAMapping",
        back_populates="graduate_attribute",
        lazy="selectin"
    )


class ProgramLearningOutcome(Base):
    """
    Program Learning Outcome (PLO) model.

    PLOs define what students will know, understand, and be able
    to do upon completion of a degree program. They are typically
    mapped to Graduate Attributes.

    Attributes:
        id: Primary key identifier
        code: Short code (e.g., "PLO1", "PLO2")
        program_id: Parent program ID
        name: PLO name
        description: Detailed description
        bloom_level: Expected Bloom's taxonomy level

    Relationships:
        program: Parent program
        ga_mappings: PLO to GA mappings
        clo_mappings: CLO to PLO mappings

    Example:
        >>> plo = ProgramLearningOutcome(
        ...     code="PLO1",
        ...     program_id=1,
        ...     name="Problem Solving",
        ...     description="Identify, formulate, and solve...",
        ...     bloom_level=BloomLevel.ANALYZE
        ... )
    """

    __tablename__ = "program_learning_outcomes"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # PLO Information
    code: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Short PLO code"
    )
    program_id: Mapped[int] = mapped_column(
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent program ID"
    )

    # Content
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="PLO name"
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Detailed description"
    )

    # Classification
    bloom_level: Mapped[BloomLevel] = mapped_column(
        SQLEnum(BloomLevel),
        default=BloomLevel.APPLY,
        nullable=False,
        comment="Expected Bloom's level"
    )
    domain: Mapped[OutcomeDomain] = mapped_column(
        SQLEnum(OutcomeDomain),
        default=OutcomeDomain.COGNITIVE,
        nullable=False,
        comment="Outcome domain"
    )
    order_index: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Display order"
    )

    # Targets
    target_attainment: Mapped[float] = mapped_column(
        Float,
        default=0.6,
        nullable=False,
        comment="Target attainment level (0-1)"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is currently active"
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

    # Unique constraint on program + code
    __table_args__ = (
        UniqueConstraint("program_id", "code", name="uq_program_plo_code"),
    )

    # Relationships
    program: Mapped["Program"] = relationship(
        "Program",
        back_populates="plos",
        lazy="joined"
    )
    ga_mappings: Mapped[List["PLOGAMapping"]] = relationship(
        "PLOGAMapping",
        back_populates="plo",
        lazy="selectin"
    )
    clo_mappings: Mapped[List["CLOPLOMapping"]] = relationship(
        "CLOPLOMapping",
        back_populates="plo",
        lazy="selectin"
    )


class CourseLearningOutcome(Base):
    """
    Course Learning Outcome (CLO) model.

    CLOs define the specific knowledge, skills, and abilities
    students should acquire from a particular course. They are
    directly assessed through course assessments.

    Attributes:
        id: Primary key identifier
        code: Short code (e.g., "CLO1", "CLO2")
        course_id: Parent course ID
        name: CLO name
        description: Detailed description
        bloom_level: Expected Bloom's taxonomy level
        assessment_weight: Weight in overall assessment

    Relationships:
        course: Parent course
        plo_mappings: CLO to PLO mappings
        assessment_mappings: CLO to assessment mappings

    Example:
        >>> clo = CourseLearningOutcome(
        ...     code="CLO1",
        ...     course_id=1,
        ...     name="Program Design",
        ...     description="Design and implement algorithms...",
        ...     bloom_level=BloomLevel.APPLY
        ... )
    """

    __tablename__ = "course_learning_outcomes"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # CLO Information
    code: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Short CLO code"
    )
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent course ID"
    )

    # Content
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="CLO name"
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Detailed description"
    )

    # Classification
    bloom_level: Mapped[BloomLevel] = mapped_column(
        SQLEnum(BloomLevel),
        default=BloomLevel.UNDERSTAND,
        nullable=False,
        comment="Expected Bloom's level"
    )
    domain: Mapped[OutcomeDomain] = mapped_column(
        SQLEnum(OutcomeDomain),
        default=OutcomeDomain.COGNITIVE,
        nullable=False,
        comment="Outcome domain"
    )
    order_index: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Display order"
    )

    # Targets and Weights
    target_attainment: Mapped[float] = mapped_column(
        Float,
        default=0.6,
        nullable=False,
        comment="Target attainment level (0-1)"
    )
    assessment_weight: Mapped[float] = mapped_column(
        Float,
        default=1.0,
        nullable=False,
        comment="Weight in assessment (0-1)"
    )

    # Keywords for LLM analysis
    keywords: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Keywords for LLM analysis (comma-separated)"
    )

    # Status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is currently active"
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

    # Unique constraint on course + code
    __table_args__ = (
        UniqueConstraint("course_id", "code", name="uq_course_clo_code"),
    )

    # Relationships
    course: Mapped["Course"] = relationship(
        "Course",
        back_populates="clos",
        lazy="joined"
    )
    plo_mappings: Mapped[List["CLOPLOMapping"]] = relationship(
        "CLOPLOMapping",
        back_populates="clo",
        lazy="selectin"
    )
    assessment_mappings: Mapped[List["AssessmentCLOMapping"]] = relationship(
        "AssessmentCLOMapping",
        back_populates="clo",
        lazy="selectin"
    )


class PLOGAMapping(Base):
    """
    Mapping between Program Learning Outcomes and Graduate Attributes.

    This table defines how PLOs contribute to GAs, with weighted
    contributions for calculating GA attainment from PLO attainment.

    Attributes:
        id: Primary key identifier
        plo_id: Program Learning Outcome ID
        ga_id: Graduate Attribute ID
        weight: Contribution weight (0-1)
        correlation_level: Strength of correlation

    Example:
        >>> mapping = PLOGAMapping(
        ...     plo_id=1,
        ...     ga_id=1,
        ...     weight=0.8,
        ...     correlation_level="high"
        ... )
    """

    __tablename__ = "plo_ga_mappings"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Foreign Keys
    plo_id: Mapped[int] = mapped_column(
        ForeignKey("program_learning_outcomes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="PLO ID"
    )
    ga_id: Mapped[int] = mapped_column(
        ForeignKey("graduate_attributes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="GA ID"
    )

    # Mapping Details
    weight: Mapped[float] = mapped_column(
        Float,
        default=1.0,
        nullable=False,
        comment="Contribution weight (0-1)"
    )
    correlation_level: Mapped[str] = mapped_column(
        String(20),
        default="medium",
        nullable=False,
        comment="Correlation: low, medium, high"
    )

    # Justification
    justification: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Mapping justification"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Unique constraint on plo + ga
    __table_args__ = (
        UniqueConstraint("plo_id", "ga_id", name="uq_plo_ga_mapping"),
    )

    # Relationships
    plo: Mapped["ProgramLearningOutcome"] = relationship(
        "ProgramLearningOutcome",
        back_populates="ga_mappings",
        lazy="joined"
    )
    graduate_attribute: Mapped["GraduateAttribute"] = relationship(
        "GraduateAttribute",
        back_populates="plo_mappings",
        lazy="joined"
    )


class CLOPLOMapping(Base):
    """
    Mapping between Course Learning Outcomes and Program Learning Outcomes.

    This table defines how CLOs contribute to PLOs, enabling the
    calculation of PLO attainment from course-level assessments.

    Attributes:
        id: Primary key identifier
        clo_id: Course Learning Outcome ID
        plo_id: Program Learning Outcome ID
        weight: Contribution weight (0-1)
        correlation_level: Strength of correlation

    Example:
        >>> mapping = CLOPLOMapping(
        ...     clo_id=1,
        ...     plo_id=1,
        ...     weight=0.5,
        ...     correlation_level="high"
        ... )
    """

    __tablename__ = "clo_plo_mappings"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Foreign Keys
    clo_id: Mapped[int] = mapped_column(
        ForeignKey("course_learning_outcomes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="CLO ID"
    )
    plo_id: Mapped[int] = mapped_column(
        ForeignKey("program_learning_outcomes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="PLO ID"
    )

    # Mapping Details
    weight: Mapped[float] = mapped_column(
        Float,
        default=1.0,
        nullable=False,
        comment="Contribution weight (0-1)"
    )
    correlation_level: Mapped[str] = mapped_column(
        String(20),
        default="medium",
        nullable=False,
        comment="Correlation: low, medium, high"
    )

    # Justification
    justification: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Mapping justification"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Unique constraint on clo + plo
    __table_args__ = (
        UniqueConstraint("clo_id", "plo_id", name="uq_clo_plo_mapping"),
    )

    # Relationships
    clo: Mapped["CourseLearningOutcome"] = relationship(
        "CourseLearningOutcome",
        back_populates="plo_mappings",
        lazy="joined"
    )
    plo: Mapped["ProgramLearningOutcome"] = relationship(
        "ProgramLearningOutcome",
        back_populates="clo_mappings",
        lazy="joined"
    )
