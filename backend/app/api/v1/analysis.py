"""
Analysis API Routes for OBE Attainment Calculation.

This module provides endpoints for:
    - CLO attainment analysis
    - PLO attainment analysis
    - GA attainment analysis
    - Trend analysis
    - LLM-powered insights generation
    - Report generation

These endpoints integrate the OBE calculation engine with the
LLM service to provide comprehensive analysis.

Author: OBE Analysis Team
Version: 1.0.0
"""

from datetime import datetime
from typing import Dict, List, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.obe_engine.calculator import (
    OBECalculator,
    CalculationMethod,
    AttainmentResult,
    CLOData,
    AssessmentData,
    ScoreData,
)
from app.obe_engine.statistics import (
    calculate_statistics,
    calculate_distribution,
    calculate_attainment_distribution,
    perform_trend_analysis,
)
from app.obe_engine.aggregator import (
    aggregate_clo_to_plo,
    aggregate_plo_to_ga,
    aggregate_by_semester,
)

router = APIRouter()


# =============================================================================
# Request/Response Schemas
# =============================================================================


class CLOAnalysisRequest(BaseModel):
    """Request schema for CLO analysis."""
    offering_id: int = Field(..., description="Course offering ID")
    calculation_method: str = Field(
        default="weighted_direct",
        description="Calculation method: direct, threshold, weighted_direct, weighted_threshold"
    )
    threshold: float = Field(default=60.0, description="Passing threshold percentage")

    class Config:
        json_schema_extra = {
            "example": {
                "offering_id": 1,
                "calculation_method": "weighted_direct",
                "threshold": 60.0
            }
        }


class PLOAnalysisRequest(BaseModel):
    """Request schema for PLO analysis."""
    program_id: int = Field(..., description="Program ID")
    semester_id: Optional[int] = Field(None, description="Specific semester (optional)")
    include_courses: Optional[List[int]] = Field(None, description="Specific course IDs to include")


class GAAnalysisRequest(BaseModel):
    """Request schema for GA analysis."""
    program_id: int = Field(..., description="Program ID")
    cohort_year: Optional[int] = Field(None, description="Specific cohort year")


class TrendAnalysisRequest(BaseModel):
    """Request schema for trend analysis."""
    scope_type: str = Field(..., description="Scope: course, program, department")
    scope_id: int = Field(..., description="ID of the scope entity")
    outcome_type: str = Field(..., description="Outcome type: CLO, PLO, GA")
    outcome_id: int = Field(..., description="Specific outcome ID")
    periods: int = Field(default=6, description="Number of periods to analyze")


class LLMInsightsRequest(BaseModel):
    """Request schema for LLM insights."""
    analysis_type: str = Field(..., description="Type: attainment, gap, improvement")
    data: Dict = Field(..., description="Analysis data")
    context: Optional[Dict] = Field(None, description="Additional context")


class AttainmentResponse(BaseModel):
    """Response schema for attainment results."""
    outcome_id: int
    outcome_code: str
    outcome_type: str
    attainment_value: float
    target_value: float
    level: str
    student_count: int
    passing_count: int
    is_target_met: bool
    gap: float
    statistics: Dict

    class Config:
        from_attributes = True


class AnalysisTaskResponse(BaseModel):
    """Response schema for analysis task."""
    task_id: int
    name: str
    analysis_type: str
    status: str
    progress: int
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]


class AnalysisResultResponse(BaseModel):
    """Response schema for analysis results."""
    id: int
    analysis_type: str
    summary: str
    overall_attainment: float
    attainment_level: str
    student_count: int
    results: List[AttainmentResponse]
    insights: Optional[str]
    recommendations: Optional[str]
    created_at: datetime


# =============================================================================
# Demo Data for Testing
# =============================================================================

def _get_demo_clo_data() -> List[CLOData]:
    """Generate demo CLO data."""
    return [
        CLOData(
            clo_id=1,
            code="CLO1",
            name="Apply programming fundamentals",
            target_attainment=0.6,
            plo_mappings={1: 0.8, 2: 0.5}
        ),
        CLOData(
            clo_id=2,
            code="CLO2",
            name="Design algorithms for problem solving",
            target_attainment=0.6,
            plo_mappings={1: 0.6, 3: 0.7}
        ),
        CLOData(
            clo_id=3,
            code="CLO3",
            name="Implement data structures",
            target_attainment=0.6,
            plo_mappings={2: 0.9, 3: 0.4}
        ),
        CLOData(
            clo_id=4,
            code="CLO4",
            name="Analyze algorithm complexity",
            target_attainment=0.6,
            plo_mappings={1: 0.5, 4: 0.8}
        ),
    ]


def _get_demo_assessment_data() -> List[AssessmentData]:
    """Generate demo assessment data with scores."""
    import random
    random.seed(42)  # For reproducibility

    assessments = [
        AssessmentData(
            assessment_id=1,
            name="Midterm Exam",
            weight=0.2,
            max_score=100,
            clo_mappings={1: 0.4, 2: 0.3, 3: 0.3},
            scores=[
                ScoreData(student_id=i, score=random.gauss(72, 12), max_score=100)
                for i in range(1, 51)
            ]
        ),
        AssessmentData(
            assessment_id=2,
            name="Final Exam",
            weight=0.4,
            max_score=100,
            clo_mappings={1: 0.25, 2: 0.25, 3: 0.25, 4: 0.25},
            scores=[
                ScoreData(student_id=i, score=random.gauss(68, 15), max_score=100)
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
                ScoreData(student_id=i, score=random.gauss(78, 10), max_score=100)
                for i in range(1, 51)
            ]
        ),
        AssessmentData(
            assessment_id=4,
            name="Project",
            weight=0.15,
            max_score=100,
            clo_mappings={2: 0.4, 3: 0.3, 4: 0.3},
            scores=[
                ScoreData(student_id=i, score=random.gauss(75, 8), max_score=100)
                for i in range(1, 51)
            ]
        ),
    ]

    return assessments


# =============================================================================
# Analysis Endpoints
# =============================================================================


@router.post(
    "/clo",
    response_model=AnalysisResultResponse,
    summary="Calculate CLO attainment",
    description="Calculate Course Learning Outcome attainment for a course offering."
)
async def analyze_clo_attainment(
    request: CLOAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Calculate CLO attainment for a course offering.

    This endpoint performs the core OBE calculation for Course Learning
    Outcomes based on assessment data.

    Args:
        request: Analysis request parameters
        background_tasks: FastAPI background tasks
        db: Database session

    Returns:
        AnalysisResultResponse: CLO attainment results with statistics
    """
    # Get calculation method
    method_map = {
        "direct": CalculationMethod.DIRECT,
        "threshold": CalculationMethod.THRESHOLD,
        "weighted_direct": CalculationMethod.WEIGHTED_DIRECT,
        "weighted_threshold": CalculationMethod.WEIGHTED_THRESHOLD,
    }
    method = method_map.get(request.calculation_method, CalculationMethod.WEIGHTED_DIRECT)

    # Initialize calculator
    calculator = OBECalculator(method=method, threshold=request.threshold)

    # Get demo data (in production, query from database)
    clos = _get_demo_clo_data()
    assessments = _get_demo_assessment_data()

    # Calculate attainment for each CLO
    results = []
    for clo in clos:
        result = calculator.calculate_clo_attainment(clo, assessments)
        results.append(result)

    # Calculate overall statistics
    attainment_values = [r.attainment_value for r in results]
    overall_attainment = sum(attainment_values) / len(attainment_values) if attainment_values else 0

    # Determine overall level
    if overall_attainment >= 0.8:
        overall_level = "excellent"
    elif overall_attainment >= 0.7:
        overall_level = "good"
    elif overall_attainment >= 0.6:
        overall_level = "satisfactory"
    else:
        overall_level = "needs_improvement"

    # Convert results to response format
    attainment_responses = [
        AttainmentResponse(
            outcome_id=r.outcome_id,
            outcome_code=r.outcome_code,
            outcome_type=r.outcome_type,
            attainment_value=r.attainment_value,
            target_value=r.target_value,
            level=r.level.value,
            student_count=r.student_count,
            passing_count=r.passing_count,
            is_target_met=r.is_target_met,
            gap=r.gap,
            statistics=r.statistics
        )
        for r in results
    ]

    return AnalysisResultResponse(
        id=1,
        analysis_type="CLO_ATTAINMENT",
        summary=f"CLO attainment analysis completed for {len(results)} outcomes. "
                f"Overall attainment: {overall_attainment:.1%}",
        overall_attainment=overall_attainment,
        attainment_level=overall_level,
        student_count=max(r.student_count for r in results) if results else 0,
        results=attainment_responses,
        insights=None,  # Would be populated by LLM in full analysis
        recommendations=None,
        created_at=datetime.utcnow()
    )


@router.post(
    "/plo",
    response_model=AnalysisResultResponse,
    summary="Calculate PLO attainment",
    description="Calculate Program Learning Outcome attainment from CLO data."
)
async def analyze_plo_attainment(
    request: PLOAnalysisRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Calculate PLO attainment for a program.

    Aggregates CLO attainment to PLO level using the defined mappings.

    Args:
        request: PLO analysis request
        db: Database session

    Returns:
        AnalysisResultResponse: PLO attainment results
    """
    # First calculate CLO attainment
    calculator = OBECalculator()
    clos = _get_demo_clo_data()
    assessments = _get_demo_assessment_data()

    clo_results = []
    for clo in clos:
        result = calculator.calculate_clo_attainment(clo, assessments)
        clo_results.append(result)

    # Define PLO data
    plo_definitions = [
        {"id": 1, "code": "PLO1", "name": "Problem Solving"},
        {"id": 2, "code": "PLO2", "name": "Technical Skills"},
        {"id": 3, "code": "PLO3", "name": "System Design"},
        {"id": 4, "code": "PLO4", "name": "Analysis"},
    ]

    # Aggregate to PLO
    plo_results = []
    for plo in plo_definitions:
        # Get mappings for this PLO from CLO data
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
                target_attainment=0.6
            )
            plo_results.append(plo_result)

    # Calculate overall
    attainment_values = [r.overall_attainment for r in plo_results]
    overall_attainment = sum(attainment_values) / len(attainment_values) if attainment_values else 0

    # Determine level
    if overall_attainment >= 0.8:
        overall_level = "excellent"
    elif overall_attainment >= 0.7:
        overall_level = "good"
    elif overall_attainment >= 0.6:
        overall_level = "satisfactory"
    else:
        overall_level = "needs_improvement"

    # Convert to response
    attainment_responses = [
        AttainmentResponse(
            outcome_id=r.aggregation_id,
            outcome_code=r.aggregation_name.split(":")[0],
            outcome_type="PLO",
            attainment_value=r.overall_attainment,
            target_value=r.target_attainment,
            level=r.attainment_level.value,
            student_count=r.statistics.get("count", 0),
            passing_count=r.statistics.get("components_meeting_target", 0),
            is_target_met=r.meets_target,
            gap=r.gap,
            statistics=r.statistics
        )
        for r in plo_results
    ]

    return AnalysisResultResponse(
        id=2,
        analysis_type="PLO_ATTAINMENT",
        summary=f"PLO attainment analysis completed for {len(plo_results)} outcomes. "
                f"Overall attainment: {overall_attainment:.1%}",
        overall_attainment=overall_attainment,
        attainment_level=overall_level,
        student_count=50,
        results=attainment_responses,
        insights=None,
        recommendations=None,
        created_at=datetime.utcnow()
    )


@router.post(
    "/trend",
    summary="Analyze attainment trends",
    description="Analyze historical trends in attainment data."
)
async def analyze_trends(
    request: TrendAnalysisRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze attainment trends over time.

    Args:
        request: Trend analysis parameters
        db: Database session

    Returns:
        dict: Trend analysis results
    """
    # Generate demo trend data
    import random
    random.seed(request.scope_id)

    base_attainment = 0.65
    trend_data = []
    semesters = ["Fall 2021", "Spring 2022", "Fall 2022", "Spring 2023", "Fall 2023", "Spring 2024"]

    for i, semester in enumerate(semesters[:request.periods]):
        # Simulate slight improvement over time
        attainment = base_attainment + (i * 0.02) + random.uniform(-0.03, 0.03)
        attainment = max(0.4, min(1.0, attainment))  # Clamp to valid range
        trend_data.append((semester, attainment))

    # Perform trend analysis
    analysis = perform_trend_analysis(trend_data)

    return {
        "scope_type": request.scope_type,
        "scope_id": request.scope_id,
        "outcome_type": request.outcome_type,
        "outcome_id": request.outcome_id,
        "trend_data": [
            {"period": period, "attainment": value}
            for period, value in trend_data
        ],
        "analysis": {
            "direction": analysis["direction"],
            "slope": analysis["slope"],
            "r_squared": analysis["r_squared"],
            "forecast_next": analysis["forecast_next"],
            "interpretation": _interpret_trend(analysis)
        }
    }


def _interpret_trend(analysis: Dict) -> str:
    """Generate trend interpretation text."""
    direction = analysis["direction"]
    slope = analysis["slope"]

    if direction == "improving":
        return f"Attainment shows a positive trend with an average increase of {slope:.2%} per period."
    elif direction == "declining":
        return f"Attainment shows a negative trend with an average decrease of {abs(slope):.2%} per period."
    else:
        return "Attainment has remained stable over the analyzed periods."


@router.get(
    "/statistics/{offering_id}",
    summary="Get detailed statistics",
    description="Get comprehensive statistics for a course offering."
)
async def get_statistics(
    offering_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed statistics for an offering.

    Args:
        offering_id: Course offering ID
        db: Database session

    Returns:
        dict: Comprehensive statistics
    """
    # Generate demo statistics
    import random
    random.seed(offering_id)

    scores = [random.gauss(72, 12) for _ in range(50)]
    scores = [max(0, min(100, s)) for s in scores]  # Clamp to 0-100

    stats = calculate_statistics(scores)
    distribution = calculate_distribution(scores, bins=10)

    # Convert scores to attainment (0-1 scale)
    attainments = [s / 100 for s in scores]
    attainment_dist = calculate_attainment_distribution(attainments)

    return {
        "offering_id": offering_id,
        "score_statistics": stats.to_dict(),
        "score_distribution": distribution.to_dict(),
        "attainment_distribution": attainment_dist.to_dict()
    }


@router.post(
    "/llm-insights",
    summary="Generate LLM-powered insights",
    description="Use AI to generate insights and recommendations from analysis data."
)
async def generate_llm_insights(
    request: LLMInsightsRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Generate AI-powered insights from analysis data.

    This endpoint uses the configured LLM service to analyze
    attainment data and generate actionable insights.

    Args:
        request: LLM analysis request
        db: Database session

    Returns:
        dict: LLM-generated insights

    Note:
        Requires LLM service to be configured with valid API keys.
    """
    from app.llm.service import get_llm_service

    llm_service = get_llm_service()

    if not llm_service.is_available:
        return {
            "status": "unavailable",
            "message": "LLM service is not configured. Please set API keys.",
            "fallback_insights": _generate_fallback_insights(request.data)
        }

    try:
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
            "usage": response.usage
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "fallback_insights": _generate_fallback_insights(request.data)
        }


def _generate_fallback_insights(data: Dict) -> str:
    """Generate basic insights without LLM."""
    insights = ["Analysis Summary:"]

    if "results" in data:
        results = data["results"]
        total = len(results)
        meeting_target = sum(1 for r in results if r.get("attainment", 0) >= r.get("target", 0.6))

        insights.append(f"- {meeting_target}/{total} outcomes meeting target attainment")

        if meeting_target < total:
            insights.append("- Action needed: Focus on outcomes below target")

    return "\n".join(insights)


@router.get(
    "/tasks",
    response_model=List[AnalysisTaskResponse],
    summary="List analysis tasks",
    description="Get list of analysis tasks for the current user."
)
async def list_analysis_tasks(
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """
    List analysis tasks.

    Args:
        status: Optional status filter
        limit: Maximum number of results
        offset: Pagination offset
        db: Database session

    Returns:
        List[AnalysisTaskResponse]: List of tasks
    """
    # Return demo tasks
    return [
        AnalysisTaskResponse(
            task_id=1,
            name="Fall 2024 CLO Analysis",
            analysis_type="CLO_ATTAINMENT",
            status="completed",
            progress=100,
            created_at=datetime.utcnow(),
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow()
        ),
        AnalysisTaskResponse(
            task_id=2,
            name="Program PLO Review",
            analysis_type="PLO_ATTAINMENT",
            status="running",
            progress=65,
            created_at=datetime.utcnow(),
            started_at=datetime.utcnow(),
            completed_at=None
        )
    ]
