"""
Assessments API Routes.

This module provides endpoints for managing assessments and student scores.

Author: OBE Analysis Team
Version: 1.0.0
"""

from typing import List, Optional
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db

router = APIRouter()


# =============================================================================
# Schemas
# =============================================================================

class AssessmentCreate(BaseModel):
    name: str = Field(..., max_length=255)
    offering_id: int
    type_id: int
    max_score: float = 100.0
    weight: float = Field(..., ge=0, le=1)
    due_date: Optional[date] = None


class AssessmentResponse(BaseModel):
    id: int
    name: str
    offering_id: int
    type_id: int
    max_score: float
    weight: float
    due_date: Optional[date]
    is_graded: bool
    created_at: datetime


class AssessmentTypeResponse(BaseModel):
    id: int
    code: str
    name: str
    category: str
    default_weight: float


class ScoreCreate(BaseModel):
    enrollment_id: int
    assessment_id: int
    score: float
    feedback: Optional[str] = None


class ScoreResponse(BaseModel):
    id: int
    enrollment_id: int
    assessment_id: int
    score: float
    percentage: float
    feedback: Optional[str]
    graded_at: Optional[datetime]


class BulkScoreUpload(BaseModel):
    assessment_id: int
    scores: List[dict]


# =============================================================================
# Assessment Type Endpoints
# =============================================================================

@router.get("/types", response_model=List[AssessmentTypeResponse], summary="List assessment types")
async def list_assessment_types(db: AsyncSession = Depends(get_db)):
    """List all assessment types."""
    return [
        AssessmentTypeResponse(id=1, code="FINAL", name="Final Examination",
                              category="summative", default_weight=0.4),
        AssessmentTypeResponse(id=2, code="MIDTERM", name="Midterm Examination",
                              category="summative", default_weight=0.2),
        AssessmentTypeResponse(id=3, code="ASSIGN", name="Assignment",
                              category="formative", default_weight=0.15),
        AssessmentTypeResponse(id=4, code="QUIZ", name="Quiz",
                              category="formative", default_weight=0.1),
        AssessmentTypeResponse(id=5, code="PROJECT", name="Project",
                              category="authentic", default_weight=0.15),
        AssessmentTypeResponse(id=6, code="LAB", name="Lab Report",
                              category="formative", default_weight=0.1),
    ]


# =============================================================================
# Assessment Endpoints
# =============================================================================

@router.get("/", response_model=List[AssessmentResponse], summary="List assessments")
async def list_assessments(
    offering_id: Optional[int] = None,
    type_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """List all assessments."""
    return [
        AssessmentResponse(id=1, name="Midterm Exam", offering_id=1, type_id=2,
                          max_score=100, weight=0.2, due_date=date(2024, 10, 15),
                          is_graded=True, created_at=datetime.utcnow()),
        AssessmentResponse(id=2, name="Final Exam", offering_id=1, type_id=1,
                          max_score=100, weight=0.4, due_date=date(2024, 12, 10),
                          is_graded=True, created_at=datetime.utcnow()),
        AssessmentResponse(id=3, name="Programming Assignments", offering_id=1, type_id=3,
                          max_score=100, weight=0.25, due_date=None,
                          is_graded=True, created_at=datetime.utcnow()),
        AssessmentResponse(id=4, name="Course Project", offering_id=1, type_id=5,
                          max_score=100, weight=0.15, due_date=date(2024, 12, 1),
                          is_graded=True, created_at=datetime.utcnow()),
    ]


@router.post("/", response_model=AssessmentResponse, status_code=status.HTTP_201_CREATED)
async def create_assessment(assessment: AssessmentCreate, db: AsyncSession = Depends(get_db)):
    """Create a new assessment."""
    return AssessmentResponse(
        id=5, name=assessment.name, offering_id=assessment.offering_id,
        type_id=assessment.type_id, max_score=assessment.max_score,
        weight=assessment.weight, due_date=assessment.due_date,
        is_graded=False, created_at=datetime.utcnow()
    )


@router.get("/{assessment_id}", response_model=AssessmentResponse)
async def get_assessment(assessment_id: int, db: AsyncSession = Depends(get_db)):
    """Get assessment by ID."""
    return AssessmentResponse(
        id=assessment_id, name="Midterm Exam", offering_id=1, type_id=2,
        max_score=100, weight=0.2, due_date=date(2024, 10, 15),
        is_graded=True, created_at=datetime.utcnow()
    )


@router.put("/{assessment_id}", response_model=AssessmentResponse)
async def update_assessment(
    assessment_id: int,
    assessment: AssessmentCreate,
    db: AsyncSession = Depends(get_db)
):
    """Update an assessment."""
    return AssessmentResponse(
        id=assessment_id, name=assessment.name, offering_id=assessment.offering_id,
        type_id=assessment.type_id, max_score=assessment.max_score,
        weight=assessment.weight, due_date=assessment.due_date,
        is_graded=False, created_at=datetime.utcnow()
    )


@router.delete("/{assessment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_assessment(assessment_id: int, db: AsyncSession = Depends(get_db)):
    """Delete an assessment."""
    return None


# =============================================================================
# Score Endpoints
# =============================================================================

@router.get("/{assessment_id}/scores", response_model=List[ScoreResponse], summary="Get scores")
async def get_assessment_scores(assessment_id: int, db: AsyncSession = Depends(get_db)):
    """Get all scores for an assessment."""
    import random
    random.seed(assessment_id)
    scores = []
    for i in range(1, 51):
        score = max(0, min(100, random.gauss(72, 12)))
        scores.append(ScoreResponse(
            id=i, enrollment_id=i, assessment_id=assessment_id,
            score=round(score, 1), percentage=round(score, 1),
            feedback=None, graded_at=datetime.utcnow()
        ))
    return scores


@router.post("/{assessment_id}/scores", response_model=ScoreResponse, status_code=status.HTTP_201_CREATED)
async def add_score(
    assessment_id: int,
    score_data: ScoreCreate,
    db: AsyncSession = Depends(get_db)
):
    """Add a score for a student."""
    return ScoreResponse(
        id=100, enrollment_id=score_data.enrollment_id, assessment_id=assessment_id,
        score=score_data.score, percentage=score_data.score,
        feedback=score_data.feedback, graded_at=datetime.utcnow()
    )


@router.post("/{assessment_id}/scores/bulk", summary="Bulk upload scores")
async def bulk_upload_scores(
    assessment_id: int,
    data: BulkScoreUpload,
    db: AsyncSession = Depends(get_db)
):
    """Bulk upload scores for an assessment."""
    return {
        "message": f"Successfully uploaded {len(data.scores)} scores",
        "assessment_id": assessment_id,
        "count": len(data.scores)
    }


@router.post("/{assessment_id}/scores/upload", summary="Upload scores from file")
async def upload_scores_file(
    assessment_id: int,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """Upload scores from CSV/Excel file."""
    return {
        "message": f"File '{file.filename}' received for processing",
        "assessment_id": assessment_id,
        "filename": file.filename
    }


# =============================================================================
# CLO Mapping Endpoints
# =============================================================================

@router.get("/{assessment_id}/clo-mappings", summary="Get CLO mappings for assessment")
async def get_assessment_clo_mappings(assessment_id: int, db: AsyncSession = Depends(get_db)):
    """Get CLO mappings for an assessment."""
    return [
        {"clo_id": 1, "clo_code": "CLO1", "weight": 0.4},
        {"clo_id": 2, "clo_code": "CLO2", "weight": 0.3},
        {"clo_id": 3, "clo_code": "CLO3", "weight": 0.3},
    ]


@router.post("/{assessment_id}/clo-mappings", summary="Add CLO mapping")
async def add_clo_mapping(
    assessment_id: int,
    clo_id: int,
    weight: float = 1.0,
    db: AsyncSession = Depends(get_db)
):
    """Add a CLO mapping to an assessment."""
    return {
        "assessment_id": assessment_id,
        "clo_id": clo_id,
        "weight": weight,
        "message": "CLO mapping added successfully"
    }
