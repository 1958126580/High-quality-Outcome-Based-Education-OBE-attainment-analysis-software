"""
Analysis Models for OBE Attainment Analysis System.

This module defines models for analysis tasks and results:
    - AnalysisTask: Background analysis job tracking
    - AnalysisResult: Computed analysis results
    - AttainmentRecord: Historical attainment data
    - ImprovementPlan: Generated improvement recommendations

These models store the outputs of the OBE calculation engine
and LLM-powered analysis features.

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
    func,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    pass


class TaskStatus(str, Enum):
    """
    Status of analysis tasks.

    Tasks go through a lifecycle from creation to completion:
        - PENDING: Task created, waiting to start
        - RUNNING: Task is currently executing
        - COMPLETED: Task finished successfully
        - FAILED: Task encountered an error
        - CANCELLED: Task was cancelled by user
    """
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AnalysisType(str, Enum):
    """
    Types of analysis that can be performed.

    Different analysis types produce different outputs:
        - CLO_ATTAINMENT: Course Learning Outcome analysis
        - PLO_ATTAINMENT: Program Learning Outcome analysis
        - GA_ATTAINMENT: Graduate Attribute analysis
        - COHORT_ANALYSIS: Batch/cohort comparison
        - TREND_ANALYSIS: Historical trend analysis
        - GAP_ANALYSIS: Identify gaps in attainment
        - LLM_INSIGHTS: AI-powered insights generation
        - FULL_REPORT: Complete OBE report
    """
    CLO_ATTAINMENT = "clo_attainment"
    PLO_ATTAINMENT = "plo_attainment"
    GA_ATTAINMENT = "ga_attainment"
    COHORT_ANALYSIS = "cohort_analysis"
    TREND_ANALYSIS = "trend_analysis"
    GAP_ANALYSIS = "gap_analysis"
    LLM_INSIGHTS = "llm_insights"
    FULL_REPORT = "full_report"


class AttainmentLevel(str, Enum):
    """
    Attainment level classification.

    Used to categorize attainment results:
        - EXCELLENT: >= 80% attainment
        - GOOD: >= 70% attainment
        - SATISFACTORY: >= 60% attainment
        - NEEDS_IMPROVEMENT: < 60% attainment
    """
    EXCELLENT = "excellent"
    GOOD = "good"
    SATISFACTORY = "satisfactory"
    NEEDS_IMPROVEMENT = "needs_improvement"


class AnalysisTask(Base):
    """
    Analysis Task model for tracking background analysis jobs.

    Analysis tasks are submitted via the web interface and
    processed asynchronously by the Celery task queue.

    Attributes:
        id: Primary key identifier
        name: Task name/title
        analysis_type: Type of analysis
        status: Current task status
        user_id: User who created the task
        parameters: Task parameters (JSON)
        progress: Completion percentage
        result_id: Reference to result (when completed)
        error_message: Error details (if failed)

    Example:
        >>> task = AnalysisTask(
        ...     name="Fall 2024 CLO Analysis",
        ...     analysis_type=AnalysisType.CLO_ATTAINMENT,
        ...     user_id=1,
        ...     parameters={"offering_id": 1}
        ... )
    """

    __tablename__ = "analysis_tasks"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Task Information
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Task name/title"
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Task description"
    )
    analysis_type: Mapped[AnalysisType] = mapped_column(
        SQLEnum(AnalysisType),
        nullable=False,
        index=True,
        comment="Type of analysis"
    )

    # Task Status
    status: Mapped[TaskStatus] = mapped_column(
        SQLEnum(TaskStatus),
        default=TaskStatus.PENDING,
        nullable=False,
        index=True,
        comment="Current status"
    )
    progress: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="Completion percentage (0-100)"
    )
    celery_task_id: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        index=True,
        comment="Celery task ID"
    )

    # User Association
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Creator user ID"
    )

    # Parameters (stored as JSON)
    parameters: Mapped[Optional[dict]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Task parameters"
    )

    # Results
    result_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("analysis_results.id", ondelete="SET NULL"),
        nullable=True,
        comment="Result ID when completed"
    )
    error_message: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Error message if failed"
    )

    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Task start time"
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Task completion time"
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

    # Relationships
    result: Mapped[Optional["AnalysisResult"]] = relationship(
        "AnalysisResult",
        foreign_keys=[result_id],
        lazy="joined"
    )

    @property
    def duration_seconds(self) -> Optional[float]:
        """Calculate task duration in seconds."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None


class AnalysisResult(Base):
    """
    Analysis Result model for storing computed results.

    Results contain the output of analysis tasks, including
    attainment scores, statistics, and LLM-generated insights.

    Attributes:
        id: Primary key identifier
        analysis_type: Type of analysis performed
        offering_id: Course offering (if applicable)
        program_id: Program (if applicable)
        semester_id: Semester (if applicable)
        summary: Result summary
        data: Detailed result data (JSON)
        insights: LLM-generated insights

    Example:
        >>> result = AnalysisResult(
        ...     analysis_type=AnalysisType.CLO_ATTAINMENT,
        ...     offering_id=1,
        ...     summary="CLO attainment analysis completed",
        ...     data={"clo_scores": {...}}
        ... )
    """

    __tablename__ = "analysis_results"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Analysis Information
    analysis_type: Mapped[AnalysisType] = mapped_column(
        SQLEnum(AnalysisType),
        nullable=False,
        index=True,
        comment="Type of analysis"
    )

    # Scope (one or more will be set based on analysis type)
    offering_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("course_offerings.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Course offering ID"
    )
    program_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("programs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Program ID"
    )
    semester_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("semesters.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Semester ID"
    )

    # Summary
    summary: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Result summary"
    )

    # Detailed Results (stored as JSON)
    data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        comment="Detailed result data"
    )

    # Statistics
    overall_attainment: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Overall attainment score (0-1)"
    )
    attainment_level: Mapped[Optional[AttainmentLevel]] = mapped_column(
        SQLEnum(AttainmentLevel),
        nullable=True,
        comment="Attainment level classification"
    )
    student_count: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Number of students analyzed"
    )
    assessment_count: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Number of assessments analyzed"
    )

    # LLM Analysis
    insights: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="LLM-generated insights"
    )
    recommendations: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="LLM-generated recommendations"
    )

    # Metadata
    version: Mapped[str] = mapped_column(
        String(20),
        default="1.0",
        nullable=False,
        comment="Result schema version"
    )
    is_final: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Is final/official result"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    attainment_records: Mapped[List["AttainmentRecord"]] = relationship(
        "AttainmentRecord",
        back_populates="analysis_result",
        lazy="selectin"
    )
    improvement_plans: Mapped[List["ImprovementPlan"]] = relationship(
        "ImprovementPlan",
        back_populates="analysis_result",
        lazy="selectin"
    )


class AttainmentRecord(Base):
    """
    Attainment Record model for detailed attainment data.

    This model stores individual attainment calculations for
    each CLO, PLO, or GA, enabling historical tracking.

    Attributes:
        id: Primary key identifier
        analysis_result_id: Parent analysis result
        outcome_type: Type of outcome (CLO, PLO, GA)
        outcome_id: ID of the outcome
        attainment_value: Calculated attainment (0-1)
        target_value: Target attainment
        student_count: Number of students
        statistics: Detailed statistics (JSON)

    Example:
        >>> record = AttainmentRecord(
        ...     analysis_result_id=1,
        ...     outcome_type="CLO",
        ...     outcome_id=1,
        ...     attainment_value=0.75,
        ...     target_value=0.60
        ... )
    """

    __tablename__ = "attainment_records"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Analysis Result
    analysis_result_id: Mapped[int] = mapped_column(
        ForeignKey("analysis_results.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent analysis result ID"
    )

    # Outcome Reference
    outcome_type: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        index=True,
        comment="Outcome type: CLO, PLO, GA"
    )
    outcome_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        index=True,
        comment="Outcome ID"
    )
    outcome_code: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        comment="Outcome code (e.g., CLO1)"
    )
    outcome_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Outcome name"
    )

    # Attainment Data
    attainment_value: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        comment="Calculated attainment (0-1)"
    )
    target_value: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.6,
        comment="Target attainment (0-1)"
    )
    attainment_level: Mapped[AttainmentLevel] = mapped_column(
        SQLEnum(AttainmentLevel),
        nullable=False,
        comment="Attainment level"
    )

    # Statistics
    student_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Number of students"
    )
    passing_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        comment="Number passing threshold"
    )
    average_score: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Average score"
    )
    std_deviation: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Standard deviation"
    )
    min_score: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Minimum score"
    )
    max_score: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
        comment="Maximum score"
    )

    # Additional Statistics (JSON)
    statistics: Mapped[Optional[dict]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Additional statistics"
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Relationships
    analysis_result: Mapped["AnalysisResult"] = relationship(
        "AnalysisResult",
        back_populates="attainment_records",
        lazy="joined"
    )

    @property
    def is_target_met(self) -> bool:
        """Check if attainment meets target."""
        return self.attainment_value >= self.target_value

    @property
    def passing_percentage(self) -> float:
        """Calculate percentage of students passing."""
        if self.student_count > 0:
            return (self.passing_count / self.student_count) * 100
        return 0.0


class ImprovementPlan(Base):
    """
    Improvement Plan model for generated recommendations.

    Based on attainment analysis, the system generates
    actionable improvement plans for continuous enhancement.

    Attributes:
        id: Primary key identifier
        analysis_result_id: Parent analysis result
        title: Plan title
        category: Improvement category
        priority: Priority level (1-5)
        description: Detailed description
        actions: Recommended actions (JSON)
        expected_impact: Expected improvement

    Example:
        >>> plan = ImprovementPlan(
        ...     analysis_result_id=1,
        ...     title="Enhance CLO1 Assessment",
        ...     category="assessment",
        ...     priority=1,
        ...     description="Add more practical exercises..."
        ... )
    """

    __tablename__ = "improvement_plans"

    # Primary Key
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # Analysis Result
    analysis_result_id: Mapped[int] = mapped_column(
        ForeignKey("analysis_results.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Parent analysis result ID"
    )

    # Plan Information
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Plan title"
    )
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
        comment="Category: curriculum, assessment, teaching, resources"
    )
    priority: Mapped[int] = mapped_column(
        Integer,
        default=3,
        nullable=False,
        comment="Priority level (1=highest, 5=lowest)"
    )

    # Content
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="Detailed description"
    )
    rationale: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Rationale for recommendation"
    )

    # Actions (stored as JSON array)
    actions: Mapped[Optional[list]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Recommended actions"
    )

    # Impact
    expected_impact: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Expected improvement"
    )
    target_outcomes: Mapped[Optional[list]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Target CLO/PLO/GA IDs"
    )

    # Status
    status: Mapped[str] = mapped_column(
        String(20),
        default="proposed",
        nullable=False,
        comment="Status: proposed, approved, in_progress, completed, rejected"
    )
    assigned_to: Mapped[Optional[int]] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        comment="Assigned user ID"
    )

    # LLM Generation
    is_llm_generated: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Was generated by LLM"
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
    analysis_result: Mapped["AnalysisResult"] = relationship(
        "AnalysisResult",
        back_populates="improvement_plans",
        lazy="joined"
    )
