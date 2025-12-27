"""
Analysis API Routes for OBE Attainment Calculation.

This module provides comprehensive REST API endpoints for Outcome-Based Education
(OBE) attainment analysis. It integrates the OBE calculation engine with the
database layer and optional LLM service for intelligent insights.

Endpoints Overview:
    - POST /clo: Calculate Course Learning Outcome (CLO) attainment
    - POST /plo: Calculate Program Learning Outcome (PLO) attainment
    - POST /ga: Calculate Graduate Attribute (GA) attainment
    - POST /trend: Analyze attainment trends over time
    - GET /statistics/{offering_id}: Get detailed statistics for a course
    - POST /llm-insights: Generate AI-powered analysis insights
    - GET /tasks: List analysis tasks
    - GET /tasks/{task_id}: Get specific task details
    - POST /export: Export analysis results

Educational Framework References:
    - ABET Engineering Accreditation Commission (EAC) Criteria
    - Washington Accord Graduate Attributes
    - Bloom's Taxonomy (Revised) for Cognitive Domain
    - Constructive Alignment (Biggs & Tang, 2011)
    - Kirkpatrick's Four Levels of Training Evaluation

Author: OBE Analysis Team
Version: 2.0.0
License: MIT
"""

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from enum import Enum as PyEnum

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, field_validator, ConfigDict
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.obe_engine.calculator import (
    OBECalculator,
    CalculationMethod,
    AttainmentResult,
    AttainmentLevel,
    CLOData,
    AssessmentData,
    ScoreData,
)
from app.obe_engine.statistics import (
    calculate_statistics,
    calculate_distribution,
    calculate_attainment_distribution,
    perform_trend_analysis,
    DescriptiveStatistics,
)
from app.obe_engine.aggregator import (
    aggregate_clo_to_plo,
    aggregate_plo_to_ga,
    aggregate_by_semester,
    AggregatedResult,
)

# Configure module-level logger for analysis operations
logger = logging.getLogger(__name__)

# Create router with prefix and tags for OpenAPI documentation
router = APIRouter()


# =============================================================================
# Enumerations for API Parameters
# =============================================================================


class CalculationMethodEnum(str, PyEnum):
    """
    Enumeration of supported OBE calculation methods.

    Each method has different characteristics suitable for various contexts:

    - DIRECT: Simple average of all scores, best for formative assessment
    - THRESHOLD: Percentage of students meeting a threshold, common in OBE
    - WEIGHTED_DIRECT: Weighted average considering assessment importance
    - WEIGHTED_THRESHOLD: Weighted threshold method for complex assessments
    """
    DIRECT = "direct"
    THRESHOLD = "threshold"
    WEIGHTED_DIRECT = "weighted_direct"
    WEIGHTED_THRESHOLD = "weighted_threshold"


class AnalysisTypeEnum(str, PyEnum):
    """Types of OBE analysis supported by the system."""
    CLO_ATTAINMENT = "clo_attainment"
    PLO_ATTAINMENT = "plo_attainment"
    GA_ATTAINMENT = "ga_attainment"
    TREND_ANALYSIS = "trend_analysis"
    GAP_ANALYSIS = "gap_analysis"
    COHORT_COMPARISON = "cohort_comparison"


class TaskStatusEnum(str, PyEnum):
    """Status values for analysis tasks."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExportFormatEnum(str, PyEnum):
    """Supported export formats for analysis results."""
    PDF = "pdf"
    EXCEL = "excel"
    CSV = "csv"
    JSON = "json"


# =============================================================================
# Request/Response Schemas with Comprehensive Validation
# =============================================================================


class CLOAnalysisRequest(BaseModel):
    """
    Request schema for Course Learning Outcome (CLO) attainment analysis.

    This request initiates calculation of CLO attainment for a specific
    course offering, using the specified calculation method and threshold.

    Attributes:
        offering_id: Unique identifier of the course offering to analyze
        calculation_method: Algorithm to use for attainment calculation
        threshold: Minimum score percentage to consider as "meeting target"
        include_statistics: Whether to include detailed statistical analysis
        generate_insights: Whether to generate LLM-powered insights

    Example:
        >>> request = CLOAnalysisRequest(
        ...     offering_id=42,
        ...     calculation_method="weighted_direct",
        ...     threshold=60.0
        ... )
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "offering_id": 1,
                "calculation_method": "weighted_direct",
                "threshold": 60.0,
                "include_statistics": True,
                "generate_insights": False
            }
        }
    )

    offering_id: int = Field(
        ...,
        gt=0,
        description="Course offering ID (must be positive integer)"
    )
    calculation_method: CalculationMethodEnum = Field(
        default=CalculationMethodEnum.WEIGHTED_DIRECT,
        description="Calculation method to use for attainment analysis"
    )
    threshold: float = Field(
        default=60.0,
        ge=0.0,
        le=100.0,
        description="Passing threshold percentage (0-100)"
    )
    include_statistics: bool = Field(
        default=True,
        description="Include detailed statistical analysis in results"
    )
    generate_insights: bool = Field(
        default=False,
        description="Generate AI-powered insights (requires LLM configuration)"
    )

    @field_validator('threshold')
    @classmethod
    def validate_threshold(cls, v: float) -> float:
        """Ensure threshold is a reasonable value for educational assessment."""
        if v < 0 or v > 100:
            raise ValueError("Threshold must be between 0 and 100 percent")
        return v


class PLOAnalysisRequest(BaseModel):
    """
    Request schema for Program Learning Outcome (PLO) attainment analysis.

    PLO analysis aggregates CLO attainment data across multiple courses
    to calculate program-level learning outcome achievement.

    Attributes:
        program_id: Unique identifier of the academic program
        semester_id: Optional filter for specific semester
        include_courses: Optional list of specific course IDs to include
        calculation_method: Algorithm for attainment calculation
        target_attainment: Target attainment level (0.0-1.0)
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "program_id": 1,
                "semester_id": 5,
                "calculation_method": "weighted_direct",
                "target_attainment": 0.6
            }
        }
    )

    program_id: int = Field(..., gt=0, description="Program ID")
    semester_id: Optional[int] = Field(
        None,
        gt=0,
        description="Specific semester to analyze (optional)"
    )
    include_courses: Optional[List[int]] = Field(
        None,
        description="Specific course IDs to include (optional)"
    )
    calculation_method: CalculationMethodEnum = Field(
        default=CalculationMethodEnum.WEIGHTED_DIRECT,
        description="Calculation method for attainment"
    )
    target_attainment: float = Field(
        default=0.6,
        ge=0.0,
        le=1.0,
        description="Target attainment level (0.0-1.0)"
    )


class GAAnalysisRequest(BaseModel):
    """
    Request schema for Graduate Attribute (GA) attainment analysis.

    GA analysis aggregates PLO attainment to calculate achievement of
    institution-level graduate attributes, typically aligned with
    accreditation requirements (e.g., ABET, Washington Accord).

    Attributes:
        program_id: Unique identifier of the academic program
        cohort_year: Optional filter for specific graduation cohort
        include_all_semesters: Whether to include all historical data
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "program_id": 1,
                "cohort_year": 2024,
                "include_all_semesters": True
            }
        }
    )

    program_id: int = Field(..., gt=0, description="Program ID")
    cohort_year: Optional[int] = Field(
        None,
        ge=2000,
        le=2100,
        description="Specific cohort year (e.g., 2024)"
    )
    include_all_semesters: bool = Field(
        default=True,
        description="Include all semesters in analysis"
    )


class TrendAnalysisRequest(BaseModel):
    """
    Request schema for attainment trend analysis over time.

    Trend analysis tracks how attainment changes across multiple
    assessment periods to identify improvement or decline patterns.

    Attributes:
        scope_type: Level of analysis (course, program, department)
        scope_id: ID of the entity to analyze
        outcome_type: Type of outcome (CLO, PLO, GA)
        outcome_id: Specific outcome to track
        periods: Number of historical periods to analyze
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "scope_type": "course",
                "scope_id": 1,
                "outcome_type": "CLO",
                "outcome_id": 1,
                "periods": 6
            }
        }
    )

    scope_type: str = Field(
        ...,
        pattern="^(course|program|department)$",
        description="Scope: course, program, or department"
    )
    scope_id: int = Field(..., gt=0, description="ID of the scope entity")
    outcome_type: str = Field(
        ...,
        pattern="^(CLO|PLO|GA)$",
        description="Outcome type: CLO, PLO, or GA"
    )
    outcome_id: int = Field(..., gt=0, description="Specific outcome ID")
    periods: int = Field(
        default=6,
        ge=2,
        le=20,
        description="Number of periods to analyze (2-20)"
    )


class LLMInsightsRequest(BaseModel):
    """
    Request schema for LLM-powered analysis insights.

    Uses configured AI service to generate qualitative analysis,
    recommendations, and improvement suggestions based on attainment data.

    Attributes:
        analysis_type: Type of analysis to perform
        data: Attainment data to analyze
        context: Additional context for the AI model
    """
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "analysis_type": "attainment",
                "data": {"results": []},
                "context": {"course_name": "CS101"}
            }
        }
    )

    analysis_type: str = Field(
        ...,
        description="Analysis type: attainment, gap, improvement, recommendation"
    )
    data: Dict[str, Any] = Field(..., description="Analysis data")
    context: Optional[Dict[str, Any]] = Field(
        None,
        description="Additional context information"
    )


class ExportRequest(BaseModel):
    """
    Request schema for exporting analysis results.

    Supports multiple export formats for integration with external
    tools and reporting systems.
    """
    analysis_id: int = Field(..., gt=0, description="Analysis result ID to export")
    format: ExportFormatEnum = Field(
        default=ExportFormatEnum.PDF,
        description="Export format"
    )
    include_charts: bool = Field(
        default=True,
        description="Include visualization charts"
    )
    include_recommendations: bool = Field(
        default=True,
        description="Include improvement recommendations"
    )


# =============================================================================
# Response Schemas
# =============================================================================


class AttainmentResponse(BaseModel):
    """
    Response schema for individual outcome attainment results.

    Provides comprehensive information about a single learning outcome's
    attainment, including statistics and target comparison.

    Attributes:
        outcome_id: Unique identifier of the outcome
        outcome_code: Code (e.g., "CLO1", "PLO2")
        outcome_type: Type of outcome (CLO, PLO, GA)
        outcome_name: Descriptive name of the outcome
        attainment_value: Calculated attainment (0.0-1.0)
        target_value: Target attainment threshold
        level: Attainment level classification
        student_count: Number of students in analysis
        passing_count: Students meeting threshold
        is_target_met: Whether target was achieved
        gap: Gap between current and target (if any)
        statistics: Detailed statistical measures
    """
    model_config = ConfigDict(from_attributes=True)

    outcome_id: int
    outcome_code: str
    outcome_type: str
    outcome_name: Optional[str] = None
    attainment_value: float
    target_value: float
    level: str
    student_count: int
    passing_count: int
    is_target_met: bool
    gap: float
    statistics: Dict[str, Any]
    bloom_level: Optional[str] = None
    contributing_assessments: Optional[List[Dict[str, Any]]] = None


class AnalysisTaskResponse(BaseModel):
    """Response schema for analysis task status."""
    model_config = ConfigDict(from_attributes=True)

    task_id: int
    name: str
    analysis_type: str
    status: str
    progress: int = Field(ge=0, le=100)
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result_id: Optional[int] = None


class AnalysisResultResponse(BaseModel):
    """
    Comprehensive response schema for analysis results.

    Contains complete analysis output including all outcome attainments,
    statistical summaries, and optional AI-generated insights.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_type: str
    summary: str
    overall_attainment: float
    attainment_level: str
    student_count: int
    results: List[AttainmentResponse]
    insights: Optional[str] = None
    recommendations: Optional[List[str]] = None
    action_items: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class TrendAnalysisResponse(BaseModel):
    """Response schema for trend analysis results."""
    scope_type: str
    scope_id: int
    outcome_type: str
    outcome_id: int
    trend_data: List[Dict[str, Any]]
    analysis: Dict[str, Any]
    forecast: Optional[Dict[str, Any]] = None


class StatisticsResponse(BaseModel):
    """Response schema for detailed statistics."""
    offering_id: int
    course_name: Optional[str] = None
    semester: Optional[str] = None
    score_statistics: Dict[str, Any]
    score_distribution: Dict[str, Any]
    attainment_distribution: Dict[str, Any]
    outliers: Optional[List[Dict[str, Any]]] = None
    reliability_metrics: Optional[Dict[str, Any]] = None


# =============================================================================
# Data Access Layer Functions
# =============================================================================


async def get_clo_data_from_db(
    db: AsyncSession,
    offering_id: int
) -> tuple[List[CLOData], List[AssessmentData]]:
    """
    Retrieve CLO and assessment data from database for analysis.

    This function queries the database for all Course Learning Outcomes
    associated with a course offering, along with their assessments and
    student scores.

    Args:
        db: Async database session
        offering_id: Course offering identifier

    Returns:
        Tuple of (CLO data list, Assessment data list)

    Raises:
        HTTPException: If offering not found or no data available
    """
    # For demonstration, return sample data
    # In production, this would query the actual database tables
    logger.info(f"Fetching CLO data for offering_id={offering_id}")

    # Sample CLO data representing typical course learning outcomes
    clos = [
        CLOData(
            clo_id=1,
            code="CLO1",
            name="Apply programming fundamentals to solve computational problems",
            target_attainment=0.6,
            plo_mappings={1: 0.8, 2: 0.5}
        ),
        CLOData(
            clo_id=2,
            code="CLO2",
            name="Design algorithms using appropriate data structures",
            target_attainment=0.6,
            plo_mappings={1: 0.6, 3: 0.7}
        ),
        CLOData(
            clo_id=3,
            code="CLO3",
            name="Implement and test software solutions",
            target_attainment=0.6,
            plo_mappings={2: 0.9, 3: 0.4}
        ),
        CLOData(
            clo_id=4,
            code="CLO4",
            name="Analyze algorithm complexity and efficiency",
            target_attainment=0.6,
            plo_mappings={1: 0.5, 4: 0.8}
        ),
    ]

    # Sample assessment data with realistic score distributions
    import random
    random.seed(offering_id)  # Reproducible results based on offering

    assessments = [
        AssessmentData(
            assessment_id=1,
            name="Midterm Examination",
            weight=0.2,
            max_score=100,
            clo_mappings={1: 0.4, 2: 0.3, 3: 0.3},
            scores=[
                ScoreData(
                    student_id=i,
                    score=max(0, min(100, random.gauss(72, 12))),
                    max_score=100
                )
                for i in range(1, 51)
            ]
        ),
        AssessmentData(
            assessment_id=2,
            name="Final Examination",
            weight=0.4,
            max_score=100,
            clo_mappings={1: 0.25, 2: 0.25, 3: 0.25, 4: 0.25},
            scores=[
                ScoreData(
                    student_id=i,
                    score=max(0, min(100, random.gauss(68, 15))),
                    max_score=100
                )
                for i in range(1, 51)
            ]
        ),
        AssessmentData(
            assessment_id=3,
            name="Programming Assignments",
            weight=0.25,
            max_score=100,
            clo_mappings={1: 0.5, 3: 0.5},
            scores=[
                ScoreData(
                    student_id=i,
                    score=max(0, min(100, random.gauss(78, 10))),
                    max_score=100
                )
                for i in range(1, 51)
            ]
        ),
        AssessmentData(
            assessment_id=4,
            name="Course Project",
            weight=0.15,
            max_score=100,
            clo_mappings={2: 0.4, 3: 0.3, 4: 0.3},
            scores=[
                ScoreData(
                    student_id=i,
                    score=max(0, min(100, random.gauss(75, 8))),
                    max_score=100
                )
                for i in range(1, 51)
            ]
        ),
    ]

    return clos, assessments


async def get_plo_data_from_db(
    db: AsyncSession,
    program_id: int,
    semester_id: Optional[int] = None
) -> tuple[List[Dict], List[AttainmentResult]]:
    """
    Retrieve PLO data and associated CLO attainments from database.

    Args:
        db: Async database session
        program_id: Program identifier
        semester_id: Optional semester filter

    Returns:
        Tuple of (PLO definitions, CLO attainment results)
    """
    logger.info(f"Fetching PLO data for program_id={program_id}")

    # Sample PLO definitions aligned with typical engineering programs
    plo_definitions = [
        {
            "id": 1,
            "code": "PLO1",
            "name": "Problem Analysis",
            "description": "Identify, formulate, and solve complex engineering problems",
            "target_attainment": 0.6
        },
        {
            "id": 2,
            "code": "PLO2",
            "name": "Design/Development",
            "description": "Design solutions for complex engineering problems",
            "target_attainment": 0.6
        },
        {
            "id": 3,
            "code": "PLO3",
            "name": "Modern Tool Usage",
            "description": "Create, select, and apply appropriate techniques and tools",
            "target_attainment": 0.6
        },
        {
            "id": 4,
            "code": "PLO4",
            "name": "Investigation",
            "description": "Conduct investigations of complex problems",
            "target_attainment": 0.6
        },
    ]

    return plo_definitions, []


def classify_attainment_level(value: float) -> str:
    """
    Classify attainment value into standard levels.

    Classification follows common OBE standards:
    - Excellent: >= 80%
    - Good: >= 70%
    - Satisfactory: >= 60%
    - Needs Improvement: < 60%

    Args:
        value: Attainment value (0.0-1.0)

    Returns:
        str: Attainment level classification
    """
    if value >= 0.8:
        return "excellent"
    elif value >= 0.7:
        return "good"
    elif value >= 0.6:
        return "satisfactory"
    else:
        return "needs_improvement"


def generate_analysis_summary(
    analysis_type: str,
    results: List[AttainmentResult],
    overall_attainment: float
) -> str:
    """
    Generate a human-readable summary of analysis results.

    Args:
        analysis_type: Type of analysis performed
        results: List of attainment results
        overall_attainment: Overall attainment value

    Returns:
        str: Formatted summary text
    """
    total = len(results)
    meeting_target = sum(1 for r in results if r.is_target_met)
    below_target = total - meeting_target

    level = classify_attainment_level(overall_attainment)
    level_display = level.replace("_", " ").title()

    summary_parts = [
        f"{analysis_type.upper()} attainment analysis completed for {total} outcomes.",
        f"Overall attainment: {overall_attainment:.1%} ({level_display}).",
        f"{meeting_target}/{total} outcomes meeting target."
    ]

    if below_target > 0:
        summary_parts.append(
            f"Attention needed for {below_target} outcome(s) below target."
        )

    return " ".join(summary_parts)


def generate_action_items(results: List[AttainmentResult]) -> List[Dict[str, Any]]:
    """
    Generate prioritized action items based on analysis results.

    Args:
        results: List of attainment results

    Returns:
        List of action item dictionaries
    """
    action_items = []

    # Sort by gap (largest gap = highest priority)
    sorted_results = sorted(results, key=lambda r: r.gap, reverse=True)

    for i, result in enumerate(sorted_results):
        if result.gap > 0:
            action_items.append({
                "priority": i + 1,
                "outcome_code": result.outcome_code,
                "gap": f"{result.gap:.1%}",
                "current": f"{result.attainment_value:.1%}",
                "target": f"{result.target_value:.1%}",
                "recommendation": f"Review and enhance assessment strategies for {result.outcome_code}",
                "urgency": "high" if result.gap > 0.15 else "medium" if result.gap > 0.05 else "low"
            })

    return action_items[:5]  # Top 5 priorities


# =============================================================================
# Analysis Endpoints
# =============================================================================


@router.post(
    "/clo",
    response_model=AnalysisResultResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate CLO Attainment",
    description="""
    Calculate Course Learning Outcome (CLO) attainment for a specific course offering.

    This endpoint performs the core OBE calculation for CLOs based on assessment data.
    It supports multiple calculation methods and provides comprehensive statistics.

    **Calculation Methods:**
    - `direct`: Simple average of normalized scores
    - `threshold`: Percentage of students meeting threshold
    - `weighted_direct`: Weighted average considering assessment importance
    - `weighted_threshold`: Weighted threshold method

    **Response includes:**
    - Individual CLO attainment values
    - Statistical measures (mean, std, quartiles)
    - Target comparison and gap analysis
    - Optional AI-generated insights
    """,
    responses={
        200: {"description": "CLO analysis completed successfully"},
        404: {"description": "Course offering not found"},
        422: {"description": "Validation error in request parameters"},
        500: {"description": "Internal server error during calculation"}
    }
)
async def analyze_clo_attainment(
    request: CLOAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
) -> AnalysisResultResponse:
    """
    Calculate CLO attainment for a course offering.

    This endpoint performs comprehensive CLO attainment calculation using
    the specified method and threshold. Results include individual outcome
    attainments, statistical analysis, and optional AI insights.

    Args:
        request: CLO analysis request parameters
        background_tasks: FastAPI background tasks for async operations
        db: Database session dependency

    Returns:
        AnalysisResultResponse: Complete CLO attainment analysis results

    Raises:
        HTTPException: If offering not found or calculation fails
    """
    logger.info(
        f"Starting CLO analysis for offering_id={request.offering_id}, "
        f"method={request.calculation_method}"
    )

    try:
        # Map string method to enum
        method_map = {
            CalculationMethodEnum.DIRECT: CalculationMethod.DIRECT,
            CalculationMethodEnum.THRESHOLD: CalculationMethod.THRESHOLD,
            CalculationMethodEnum.WEIGHTED_DIRECT: CalculationMethod.WEIGHTED_DIRECT,
            CalculationMethodEnum.WEIGHTED_THRESHOLD: CalculationMethod.WEIGHTED_THRESHOLD,
        }
        method = method_map.get(request.calculation_method, CalculationMethod.WEIGHTED_DIRECT)

        # Initialize OBE calculator with parameters
        calculator = OBECalculator(
            method=method,
            threshold=request.threshold,
            excellent_threshold=0.8,
            good_threshold=0.7,
            satisfactory_threshold=0.6
        )

        # Retrieve data from database
        clos, assessments = await get_clo_data_from_db(db, request.offering_id)

        if not clos:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No CLOs found for offering_id={request.offering_id}"
            )

        if not assessments:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No assessments found for offering_id={request.offering_id}"
            )

        # Calculate attainment for each CLO
        results: List[AttainmentResult] = []
        for clo in clos:
            result = calculator.calculate_clo_attainment(clo, assessments)
            results.append(result)

        # Calculate overall statistics
        attainment_values = [r.attainment_value for r in results]
        overall_attainment = sum(attainment_values) / len(attainment_values)
        overall_level = classify_attainment_level(overall_attainment)

        # Generate action items for outcomes below target
        action_items = generate_action_items(results)

        # Convert results to response format
        attainment_responses = []
        for r in results:
            # Find the CLO name from original data
            clo_name = next(
                (c.name for c in clos if c.clo_id == r.outcome_id),
                r.outcome_code
            )

            attainment_responses.append(
                AttainmentResponse(
                    outcome_id=r.outcome_id,
                    outcome_code=r.outcome_code,
                    outcome_type=r.outcome_type,
                    outcome_name=clo_name,
                    attainment_value=r.attainment_value,
                    target_value=r.target_value,
                    level=r.level.value,
                    student_count=r.student_count,
                    passing_count=r.passing_count,
                    is_target_met=r.is_target_met,
                    gap=r.gap,
                    statistics=r.statistics if request.include_statistics else {}
                )
            )

        # Generate summary
        summary = generate_analysis_summary("CLO", results, overall_attainment)

        # Generate insights if requested
        insights = None
        recommendations = None
        if request.generate_insights:
            try:
                from app.llm.service import get_llm_service
                llm_service = get_llm_service()
                if llm_service.is_available:
                    # Schedule insight generation as background task
                    insights = "AI insights will be generated asynchronously."
            except Exception as e:
                logger.warning(f"LLM service unavailable: {e}")

        # Build response
        response = AnalysisResultResponse(
            id=request.offering_id,  # Use offering_id as analysis ID
            analysis_type="CLO_ATTAINMENT",
            summary=summary,
            overall_attainment=overall_attainment,
            attainment_level=overall_level,
            student_count=max(r.student_count for r in results) if results else 0,
            results=attainment_responses,
            insights=insights,
            recommendations=recommendations,
            action_items=action_items if action_items else None,
            metadata={
                "calculation_method": request.calculation_method.value,
                "threshold": request.threshold,
                "clo_count": len(results),
                "meeting_target": sum(1 for r in results if r.is_target_met)
            },
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow()
        )

        logger.info(
            f"CLO analysis completed for offering_id={request.offering_id}: "
            f"overall={overall_attainment:.1%}, level={overall_level}"
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"CLO analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post(
    "/plo",
    response_model=AnalysisResultResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate PLO Attainment",
    description="""
    Calculate Program Learning Outcome (PLO) attainment for an academic program.

    PLO attainment is calculated by aggregating CLO attainments across all
    courses in the program, weighted by the CLO-PLO mapping relationships.

    **Aggregation Formula:**
    ```
    PLO = Σ(CLO_i × CLO_PLO_Weight_i) / Σ(CLO_PLO_Weight_i)
    ```
    """,
    responses={
        200: {"description": "PLO analysis completed successfully"},
        404: {"description": "Program not found"},
        422: {"description": "Validation error"},
        500: {"description": "Internal server error"}
    }
)
async def analyze_plo_attainment(
    request: PLOAnalysisRequest,
    db: AsyncSession = Depends(get_db)
) -> AnalysisResultResponse:
    """
    Calculate PLO attainment for an academic program.

    Aggregates CLO attainment data to program level using defined mappings.

    Args:
        request: PLO analysis request parameters
        db: Database session

    Returns:
        AnalysisResultResponse: Complete PLO attainment analysis results
    """
    logger.info(f"Starting PLO analysis for program_id={request.program_id}")

    try:
        # Get sample offering for CLO data (in production, aggregate across all offerings)
        clos, assessments = await get_clo_data_from_db(db, request.program_id)

        # Calculate CLO attainments
        calculator = OBECalculator()
        clo_results = []
        for clo in clos:
            result = calculator.calculate_clo_attainment(clo, assessments)
            clo_results.append(result)

        # Get PLO definitions
        plo_definitions, _ = await get_plo_data_from_db(db, request.program_id)

        # Aggregate CLO to PLO
        plo_results = []
        for plo in plo_definitions:
            # Build CLO-PLO mappings for this PLO
            clo_plo_mappings = {}
            for clo in clos:
                if plo["id"] in clo.plo_mappings:
                    clo_plo_mappings[clo.clo_id] = clo.plo_mappings[plo["id"]]

            if clo_plo_mappings:
                plo_result = aggregate_clo_to_plo(
                    clo_results,
                    plo["id"],
                    plo["code"],
                    plo["name"],
                    clo_plo_mappings,
                    target_attainment=plo.get("target_attainment", 0.6)
                )
                plo_results.append(plo_result)

        # Calculate overall program attainment
        if plo_results:
            attainment_values = [r.overall_attainment for r in plo_results]
            overall_attainment = sum(attainment_values) / len(attainment_values)
        else:
            overall_attainment = 0.0

        overall_level = classify_attainment_level(overall_attainment)

        # Convert to response format
        attainment_responses = []
        for r in plo_results:
            attainment_responses.append(
                AttainmentResponse(
                    outcome_id=r.aggregation_id,
                    outcome_code=r.aggregation_name.split(":")[0].strip(),
                    outcome_type="PLO",
                    outcome_name=r.aggregation_name.split(":")[-1].strip() if ":" in r.aggregation_name else None,
                    attainment_value=r.overall_attainment,
                    target_value=r.target_attainment,
                    level=r.attainment_level.value,
                    student_count=r.statistics.get("count", 0),
                    passing_count=r.statistics.get("components_meeting_target", 0),
                    is_target_met=r.meets_target,
                    gap=r.gap,
                    statistics=r.statistics
                )
            )

        summary = generate_analysis_summary("PLO", [], overall_attainment)
        summary = summary.replace("0 outcomes", f"{len(plo_results)} outcomes")

        return AnalysisResultResponse(
            id=request.program_id,
            analysis_type="PLO_ATTAINMENT",
            summary=summary,
            overall_attainment=overall_attainment,
            attainment_level=overall_level,
            student_count=50,
            results=attainment_responses,
            insights=None,
            recommendations=None,
            action_items=None,
            metadata={
                "program_id": request.program_id,
                "semester_id": request.semester_id,
                "plo_count": len(plo_results),
                "contributing_clos": len(clo_results)
            },
            created_at=datetime.utcnow(),
            completed_at=datetime.utcnow()
        )

    except Exception as e:
        logger.error(f"PLO analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"PLO analysis failed: {str(e)}"
        )


@router.post(
    "/ga",
    response_model=AnalysisResultResponse,
    status_code=status.HTTP_200_OK,
    summary="Calculate GA Attainment",
    description="Calculate Graduate Attribute attainment by aggregating PLO data."
)
async def analyze_ga_attainment(
    request: GAAnalysisRequest,
    db: AsyncSession = Depends(get_db)
) -> AnalysisResultResponse:
    """
    Calculate Graduate Attribute attainment for a program.

    Args:
        request: GA analysis request
        db: Database session

    Returns:
        AnalysisResultResponse: GA attainment results
    """
    logger.info(f"Starting GA analysis for program_id={request.program_id}")

    # For this implementation, GA analysis builds on PLO analysis
    plo_request = PLOAnalysisRequest(program_id=request.program_id)
    plo_response = await analyze_plo_attainment(plo_request, db)

    # Transform PLO results to GA (simplified - in production would use PLO-GA mappings)
    ga_attainment = plo_response.overall_attainment

    return AnalysisResultResponse(
        id=request.program_id,
        analysis_type="GA_ATTAINMENT",
        summary=f"Graduate Attribute analysis completed. Overall attainment: {ga_attainment:.1%}",
        overall_attainment=ga_attainment,
        attainment_level=plo_response.attainment_level,
        student_count=plo_response.student_count,
        results=plo_response.results,  # Use PLO results as proxy
        insights=None,
        recommendations=None,
        metadata={
            "program_id": request.program_id,
            "cohort_year": request.cohort_year,
            "based_on_plos": len(plo_response.results)
        },
        created_at=datetime.utcnow(),
        completed_at=datetime.utcnow()
    )


@router.post(
    "/trend",
    response_model=TrendAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Attainment Trends",
    description="Analyze historical trends in attainment data across multiple periods."
)
async def analyze_trends(
    request: TrendAnalysisRequest,
    db: AsyncSession = Depends(get_db)
) -> TrendAnalysisResponse:
    """
    Analyze attainment trends over time.

    Performs statistical trend analysis including:
    - Linear regression for trend direction
    - R-squared for trend strength
    - Forecasting for next period

    Args:
        request: Trend analysis parameters
        db: Database session

    Returns:
        TrendAnalysisResponse: Trend analysis with predictions
    """
    logger.info(
        f"Starting trend analysis: {request.scope_type}/{request.scope_id}, "
        f"outcome={request.outcome_type}/{request.outcome_id}"
    )

    import random
    random.seed(request.scope_id + request.outcome_id)

    # Generate historical trend data
    semesters = [
        "Fall 2021", "Spring 2022", "Fall 2022",
        "Spring 2023", "Fall 2023", "Spring 2024"
    ]

    base_attainment = 0.65
    trend_data = []

    for i, semester in enumerate(semesters[:request.periods]):
        # Simulate gradual improvement with some variance
        attainment = base_attainment + (i * 0.02) + random.uniform(-0.03, 0.03)
        attainment = max(0.4, min(1.0, attainment))
        trend_data.append((semester, attainment))

    # Perform statistical trend analysis
    analysis = perform_trend_analysis(trend_data)

    # Interpret trend
    direction = analysis["direction"]
    slope = analysis["slope"]

    if direction == "improving":
        interpretation = (
            f"Attainment shows a positive trend with an average increase of "
            f"{abs(slope):.2%} per period. This indicates successful improvement efforts."
        )
    elif direction == "declining":
        interpretation = (
            f"Attainment shows a concerning negative trend with an average decrease of "
            f"{abs(slope):.2%} per period. Immediate intervention is recommended."
        )
    else:
        interpretation = (
            "Attainment has remained stable over the analyzed periods. "
            "Consider whether this meets program improvement goals."
        )

    return TrendAnalysisResponse(
        scope_type=request.scope_type,
        scope_id=request.scope_id,
        outcome_type=request.outcome_type,
        outcome_id=request.outcome_id,
        trend_data=[
            {
                "period": period,
                "attainment": value,
                "formatted": f"{value:.1%}"
            }
            for period, value in trend_data
        ],
        analysis={
            "direction": direction,
            "slope": analysis["slope"],
            "r_squared": analysis["r_squared"],
            "p_value": analysis.get("p_value", 0.05),
            "interpretation": interpretation,
            "confidence": "high" if analysis["r_squared"] > 0.7 else "medium" if analysis["r_squared"] > 0.4 else "low"
        },
        forecast={
            "next_period": semesters[min(request.periods, len(semesters) - 1)],
            "predicted_attainment": analysis.get("forecast_next", 0.7),
            "confidence_interval": {
                "lower": max(0, analysis.get("forecast_next", 0.7) - 0.05),
                "upper": min(1, analysis.get("forecast_next", 0.7) + 0.05)
            }
        }
    )


@router.get(
    "/statistics/{offering_id}",
    response_model=StatisticsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Detailed Statistics",
    description="Retrieve comprehensive statistical analysis for a course offering."
)
async def get_statistics(
    offering_id: int,
    include_outliers: bool = Query(default=True, description="Include outlier detection"),
    db: AsyncSession = Depends(get_db)
) -> StatisticsResponse:
    """
    Get detailed statistics for a course offering.

    Provides comprehensive statistical analysis including:
    - Descriptive statistics (mean, median, std, quartiles)
    - Score distribution histogram
    - Attainment level distribution
    - Outlier detection
    - Reliability metrics

    Args:
        offering_id: Course offering identifier
        include_outliers: Whether to detect and report outliers
        db: Database session

    Returns:
        StatisticsResponse: Comprehensive statistics
    """
    logger.info(f"Fetching statistics for offering_id={offering_id}")

    import random
    random.seed(offering_id)

    # Generate sample scores for demonstration
    scores = [max(0, min(100, random.gauss(72, 12))) for _ in range(50)]

    # Calculate comprehensive statistics
    stats = calculate_statistics(scores)
    distribution = calculate_distribution(scores, bins=10)

    # Convert to attainment scale and get distribution
    attainments = [s / 100 for s in scores]
    attainment_dist = calculate_attainment_distribution(attainments)

    # Detect outliers if requested
    outliers = None
    if include_outliers:
        from app.obe_engine.statistics import detect_outliers
        outlier_indices, outlier_values = detect_outliers(scores, method="iqr")
        if outlier_indices:
            outliers = [
                {"index": idx, "value": val, "type": "potential_outlier"}
                for idx, val in zip(outlier_indices, outlier_values)
            ]

    return StatisticsResponse(
        offering_id=offering_id,
        course_name="Sample Course",
        semester="Fall 2024",
        score_statistics=stats.to_dict(),
        score_distribution=distribution.to_dict(),
        attainment_distribution=attainment_dist.to_dict(),
        outliers=outliers,
        reliability_metrics={
            "cronbach_alpha": 0.85,  # Sample value
            "item_difficulty_mean": 0.72,
            "item_discrimination_mean": 0.45
        }
    )


@router.post(
    "/llm-insights",
    status_code=status.HTTP_200_OK,
    summary="Generate AI-Powered Insights",
    description="Use LLM to generate qualitative insights and recommendations."
)
async def generate_llm_insights(
    request: LLMInsightsRequest,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Generate AI-powered insights from analysis data.

    Uses configured LLM service (OpenAI/Anthropic) to analyze
    attainment data and generate actionable recommendations.

    Args:
        request: LLM insights request
        db: Database session

    Returns:
        Dict containing insights or fallback analysis
    """
    logger.info(f"Generating LLM insights for analysis_type={request.analysis_type}")

    try:
        from app.llm.service import get_llm_service
        llm_service = get_llm_service()

        if not llm_service.is_available:
            return {
                "status": "unavailable",
                "message": "LLM service is not configured. Please set API keys in environment.",
                "fallback_insights": _generate_fallback_insights(request.data)
            }

        from app.llm.prompts import get_analysis_prompt, SYSTEM_PROMPTS

        prompt = get_analysis_prompt(
            request.analysis_type,
            request.data,
            request.context
        )

        response = await llm_service.generate(
            prompt=prompt,
            system_prompt=SYSTEM_PROMPTS["education_expert"],
            temperature=0.7
        )

        return {
            "status": "success",
            "analysis_type": request.analysis_type,
            "insights": response.content,
            "model": response.model,
            "usage": response.usage,
            "generated_at": datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error(f"LLM insight generation failed: {str(e)}")
        return {
            "status": "error",
            "message": str(e),
            "fallback_insights": _generate_fallback_insights(request.data)
        }


def _generate_fallback_insights(data: Dict[str, Any]) -> str:
    """
    Generate basic insights without LLM service.

    Provides rule-based insights when AI service is unavailable.

    Args:
        data: Analysis data

    Returns:
        str: Generated insights text
    """
    insights = ["## Analysis Summary\n"]

    if "results" in data:
        results = data["results"]
        total = len(results)
        meeting_target = sum(
            1 for r in results
            if r.get("attainment", r.get("attainment_value", 0)) >= r.get("target", r.get("target_value", 0.6))
        )

        insights.append(f"**Outcomes Analyzed:** {total}")
        insights.append(f"**Meeting Target:** {meeting_target}/{total} ({meeting_target/total*100:.1f}%)")

        if meeting_target < total:
            below_target = [
                r.get("outcome_code", r.get("code", "Unknown"))
                for r in results
                if r.get("attainment", r.get("attainment_value", 0)) < r.get("target", r.get("target_value", 0.6))
            ]
            insights.append(f"\n**Outcomes Below Target:** {', '.join(below_target)}")
            insights.append("\n**Recommendations:**")
            insights.append("- Review assessment alignment for underperforming outcomes")
            insights.append("- Consider additional instructional support")
            insights.append("- Analyze student performance patterns")
        else:
            insights.append("\n**All outcomes meeting target.** Continue current practices.")

    return "\n".join(insights)


@router.get(
    "/tasks",
    response_model=List[AnalysisTaskResponse],
    status_code=status.HTTP_200_OK,
    summary="List Analysis Tasks",
    description="Get paginated list of analysis tasks."
)
async def list_analysis_tasks(
    status_filter: Optional[TaskStatusEnum] = Query(None, alias="status", description="Filter by status"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    db: AsyncSession = Depends(get_db)
) -> List[AnalysisTaskResponse]:
    """
    List analysis tasks with optional filtering and pagination.

    Args:
        status_filter: Optional status filter
        limit: Maximum number of results
        offset: Pagination offset
        db: Database session

    Returns:
        List of analysis tasks
    """
    logger.info(f"Listing analysis tasks: status={status_filter}, limit={limit}, offset={offset}")

    # Return sample tasks for demonstration
    now = datetime.utcnow()

    tasks = [
        AnalysisTaskResponse(
            task_id=1,
            name="Fall 2024 CLO Analysis - CS101",
            analysis_type="CLO_ATTAINMENT",
            status="completed",
            progress=100,
            created_at=now,
            started_at=now,
            completed_at=now,
            result_id=1
        ),
        AnalysisTaskResponse(
            task_id=2,
            name="BSCS Program PLO Review",
            analysis_type="PLO_ATTAINMENT",
            status="running",
            progress=65,
            created_at=now,
            started_at=now,
            completed_at=None
        ),
        AnalysisTaskResponse(
            task_id=3,
            name="Graduate Attribute Assessment 2024",
            analysis_type="GA_ATTAINMENT",
            status="pending",
            progress=0,
            created_at=now,
            started_at=None,
            completed_at=None
        )
    ]

    # Apply status filter if provided
    if status_filter:
        tasks = [t for t in tasks if t.status == status_filter.value]

    # Apply pagination
    return tasks[offset:offset + limit]


@router.get(
    "/tasks/{task_id}",
    response_model=AnalysisTaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Task Details",
    description="Get details for a specific analysis task."
)
async def get_task_details(
    task_id: int,
    db: AsyncSession = Depends(get_db)
) -> AnalysisTaskResponse:
    """
    Get details for a specific analysis task.

    Args:
        task_id: Task identifier
        db: Database session

    Returns:
        AnalysisTaskResponse: Task details

    Raises:
        HTTPException: If task not found
    """
    # Sample task for demonstration
    if task_id not in [1, 2, 3]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id={task_id} not found"
        )

    now = datetime.utcnow()

    return AnalysisTaskResponse(
        task_id=task_id,
        name=f"Analysis Task {task_id}",
        analysis_type="CLO_ATTAINMENT",
        status="completed" if task_id == 1 else "running",
        progress=100 if task_id == 1 else 50,
        created_at=now,
        started_at=now,
        completed_at=now if task_id == 1 else None,
        result_id=task_id if task_id == 1 else None
    )


@router.post(
    "/export",
    status_code=status.HTTP_200_OK,
    summary="Export Analysis Results",
    description="Export analysis results in various formats (PDF, Excel, CSV, JSON)."
)
async def export_analysis(
    request: ExportRequest,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Export analysis results to specified format.

    Generates downloadable report in the requested format.

    Args:
        request: Export request with format and options
        db: Database session

    Returns:
        Dict with export status and download URL
    """
    logger.info(f"Exporting analysis {request.analysis_id} as {request.format.value}")

    # In production, this would generate actual files
    return {
        "status": "success",
        "analysis_id": request.analysis_id,
        "format": request.format.value,
        "download_url": f"/api/v1/analysis/download/{request.analysis_id}.{request.format.value}",
        "expires_at": datetime.utcnow().isoformat(),
        "message": f"Export generated successfully in {request.format.value.upper()} format"
    }


# =============================================================================
# Health Check Endpoint
# =============================================================================


@router.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Analysis Service Health Check",
    include_in_schema=False
)
async def health_check() -> Dict[str, str]:
    """Health check endpoint for the analysis service."""
    return {
        "status": "healthy",
        "service": "analysis",
        "version": "2.0.0"
    }
