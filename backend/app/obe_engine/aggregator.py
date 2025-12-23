"""
Attainment Aggregation Module for OBE Analysis.

This module provides functions for aggregating attainment data
across multiple dimensions:
    - CLO to PLO aggregation
    - PLO to GA aggregation
    - Semester-wise aggregation
    - Cohort-based aggregation
    - Department/Program-level aggregation

The aggregation follows the standard OBE hierarchy and supports
both weighted and unweighted calculations.

Author: OBE Analysis Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import numpy as np

from app.obe_engine.calculator import AttainmentResult, AttainmentLevel


@dataclass
class AggregatedResult:
    """
    Result of aggregated attainment calculation.

    Attributes:
        aggregation_type: Type of aggregation performed
        aggregation_id: Identifier for the aggregation scope
        aggregation_name: Human-readable name
        overall_attainment: Weighted overall attainment
        target_attainment: Target attainment level
        component_count: Number of components aggregated
        components: Individual component results
        statistics: Aggregated statistics
        meets_target: Whether target is met
    """
    aggregation_type: str
    aggregation_id: int
    aggregation_name: str
    overall_attainment: float
    target_attainment: float
    component_count: int
    components: List[Dict] = field(default_factory=list)
    statistics: Dict = field(default_factory=dict)

    @property
    def meets_target(self) -> bool:
        """Check if overall attainment meets target."""
        return self.overall_attainment >= self.target_attainment

    @property
    def gap(self) -> float:
        """Calculate gap from target."""
        return max(0, self.target_attainment - self.overall_attainment)

    @property
    def attainment_level(self) -> AttainmentLevel:
        """Classify overall attainment level."""
        if self.overall_attainment >= 0.8:
            return AttainmentLevel.EXCELLENT
        elif self.overall_attainment >= 0.7:
            return AttainmentLevel.GOOD
        elif self.overall_attainment >= 0.6:
            return AttainmentLevel.SATISFACTORY
        else:
            return AttainmentLevel.NEEDS_IMPROVEMENT

    def to_dict(self) -> Dict:
        """Convert to dictionary representation."""
        return {
            "aggregation_type": self.aggregation_type,
            "aggregation_id": self.aggregation_id,
            "aggregation_name": self.aggregation_name,
            "overall_attainment": self.overall_attainment,
            "target_attainment": self.target_attainment,
            "component_count": self.component_count,
            "components": self.components,
            "statistics": self.statistics,
            "meets_target": self.meets_target,
            "gap": self.gap,
            "attainment_level": self.attainment_level.value
        }


def aggregate_clo_to_plo(
    clo_results: List[AttainmentResult],
    plo_id: int,
    plo_code: str,
    plo_name: str,
    clo_plo_mappings: Dict[int, float],
    target_attainment: float = 0.6
) -> AggregatedResult:
    """
    Aggregate CLO attainments to PLO level.

    Calculates PLO attainment by weighted aggregation of
    contributing CLO attainments.

    Formula:
        PLO = Σ(CLO_i × Weight_i) / Σ(Weight_i)

    Args:
        clo_results: List of CLO attainment results
        plo_id: PLO identifier
        plo_code: PLO code (e.g., "PLO1")
        plo_name: PLO name
        clo_plo_mappings: CLO ID to weight mapping
        target_attainment: Target attainment level

    Returns:
        AggregatedResult: Aggregated PLO attainment

    Example:
        >>> clo_results = [clo1_result, clo2_result, clo3_result]
        >>> mappings = {1: 0.5, 2: 0.3, 3: 0.2}
        >>> plo_result = aggregate_clo_to_plo(
        ...     clo_results, 1, "PLO1", "Problem Solving", mappings
        ... )
        >>> print(f"PLO1 Attainment: {plo_result.overall_attainment:.2%}")
    """
    weighted_sum = 0.0
    total_weight = 0.0
    components = []
    attainments = []

    for clo_result in clo_results:
        if clo_result.outcome_id not in clo_plo_mappings:
            continue

        weight = clo_plo_mappings[clo_result.outcome_id]
        weighted_sum += clo_result.attainment_value * weight
        total_weight += weight
        attainments.append(clo_result.attainment_value)

        components.append({
            "clo_id": clo_result.outcome_id,
            "clo_code": clo_result.outcome_code,
            "attainment": clo_result.attainment_value,
            "weight": weight,
            "weighted_contribution": clo_result.attainment_value * weight,
            "meets_target": clo_result.is_target_met,
            "level": clo_result.level.value
        })

    # Calculate overall attainment
    overall_attainment = weighted_sum / total_weight if total_weight > 0 else 0.0

    # Calculate statistics
    statistics = {
        "count": len(attainments),
        "mean": float(np.mean(attainments)) if attainments else 0.0,
        "std": float(np.std(attainments)) if attainments else 0.0,
        "min": float(np.min(attainments)) if attainments else 0.0,
        "max": float(np.max(attainments)) if attainments else 0.0,
        "total_weight": total_weight,
        "components_meeting_target": sum(1 for c in components if c["meets_target"]),
        "components_below_target": sum(1 for c in components if not c["meets_target"])
    }

    return AggregatedResult(
        aggregation_type="PLO",
        aggregation_id=plo_id,
        aggregation_name=f"{plo_code}: {plo_name}",
        overall_attainment=overall_attainment,
        target_attainment=target_attainment,
        component_count=len(components),
        components=components,
        statistics=statistics
    )


def aggregate_plo_to_ga(
    plo_results: List[AggregatedResult],
    ga_id: int,
    ga_code: str,
    ga_name: str,
    plo_ga_mappings: Dict[int, float],
    target_attainment: float = 0.6
) -> AggregatedResult:
    """
    Aggregate PLO attainments to GA level.

    Calculates GA attainment by weighted aggregation of
    contributing PLO attainments.

    Formula:
        GA = Σ(PLO_i × Weight_i) / Σ(Weight_i)

    Args:
        plo_results: List of PLO aggregated results
        ga_id: GA identifier
        ga_code: GA code (e.g., "GA1")
        ga_name: GA name
        plo_ga_mappings: PLO ID to weight mapping
        target_attainment: Target attainment level

    Returns:
        AggregatedResult: Aggregated GA attainment

    Example:
        >>> plo_results = [plo1_result, plo2_result]
        >>> mappings = {1: 0.6, 2: 0.4}
        >>> ga_result = aggregate_plo_to_ga(
        ...     plo_results, 1, "GA1", "Engineering Knowledge", mappings
        ... )
    """
    weighted_sum = 0.0
    total_weight = 0.0
    components = []
    attainments = []

    for plo_result in plo_results:
        if plo_result.aggregation_id not in plo_ga_mappings:
            continue

        weight = plo_ga_mappings[plo_result.aggregation_id]
        weighted_sum += plo_result.overall_attainment * weight
        total_weight += weight
        attainments.append(plo_result.overall_attainment)

        components.append({
            "plo_id": plo_result.aggregation_id,
            "plo_name": plo_result.aggregation_name,
            "attainment": plo_result.overall_attainment,
            "weight": weight,
            "weighted_contribution": plo_result.overall_attainment * weight,
            "meets_target": plo_result.meets_target,
            "level": plo_result.attainment_level.value,
            "clo_count": plo_result.component_count
        })

    # Calculate overall attainment
    overall_attainment = weighted_sum / total_weight if total_weight > 0 else 0.0

    # Calculate statistics
    statistics = {
        "count": len(attainments),
        "mean": float(np.mean(attainments)) if attainments else 0.0,
        "std": float(np.std(attainments)) if attainments else 0.0,
        "min": float(np.min(attainments)) if attainments else 0.0,
        "max": float(np.max(attainments)) if attainments else 0.0,
        "total_weight": total_weight,
        "components_meeting_target": sum(1 for c in components if c["meets_target"]),
        "components_below_target": sum(1 for c in components if not c["meets_target"])
    }

    return AggregatedResult(
        aggregation_type="GA",
        aggregation_id=ga_id,
        aggregation_name=f"{ga_code}: {ga_name}",
        overall_attainment=overall_attainment,
        target_attainment=target_attainment,
        component_count=len(components),
        components=components,
        statistics=statistics
    )


@dataclass
class SemesterAggregation:
    """
    Semester-level aggregation result.

    Attributes:
        semester_id: Semester identifier
        semester_name: Semester name (e.g., "Fall 2024")
        course_count: Number of courses
        student_count: Total students
        overall_attainment: Overall attainment for semester
        course_results: Individual course results
        clo_summary: Summary of CLO attainments
        trends: Trend indicators
    """
    semester_id: int
    semester_name: str
    course_count: int
    student_count: int
    overall_attainment: float
    course_results: List[Dict] = field(default_factory=list)
    clo_summary: Dict = field(default_factory=dict)
    trends: Dict = field(default_factory=dict)


def aggregate_by_semester(
    semester_id: int,
    semester_name: str,
    course_attainments: List[Dict],
    target_attainment: float = 0.6
) -> SemesterAggregation:
    """
    Aggregate attainment data by semester.

    Combines attainment data from all courses in a semester
    to provide a semester-level view.

    Args:
        semester_id: Semester identifier
        semester_name: Semester name
        course_attainments: List of course attainment data
            Each dict should have: course_id, course_name, credit_hours,
            student_count, clo_results
        target_attainment: Target attainment level

    Returns:
        SemesterAggregation: Semester-level aggregated data

    Example:
        >>> courses = [
        ...     {"course_id": 1, "course_name": "CS101", "credit_hours": 3,
        ...      "student_count": 50, "clo_results": [...]}
        ... ]
        >>> semester_result = aggregate_by_semester(1, "Fall 2024", courses)
    """
    total_credits = 0
    weighted_attainment_sum = 0.0
    total_students = 0
    course_results = []
    all_clo_attainments = []

    for course in course_attainments:
        credit_hours = course.get("credit_hours", 3)
        student_count = course.get("student_count", 0)
        clo_results = course.get("clo_results", [])

        # Calculate course-level attainment from CLOs
        if clo_results:
            course_attainment = np.mean([clo["attainment"] for clo in clo_results])
            all_clo_attainments.extend([clo["attainment"] for clo in clo_results])
        else:
            course_attainment = 0.0

        weighted_attainment_sum += course_attainment * credit_hours
        total_credits += credit_hours
        total_students += student_count

        course_results.append({
            "course_id": course.get("course_id"),
            "course_name": course.get("course_name"),
            "credit_hours": credit_hours,
            "student_count": student_count,
            "attainment": course_attainment,
            "clo_count": len(clo_results),
            "meets_target": course_attainment >= target_attainment
        })

    # Overall semester attainment (credit-weighted)
    overall_attainment = weighted_attainment_sum / total_credits if total_credits > 0 else 0.0

    # CLO Summary
    clo_summary = {
        "total_clos": len(all_clo_attainments),
        "mean_attainment": float(np.mean(all_clo_attainments)) if all_clo_attainments else 0.0,
        "std_attainment": float(np.std(all_clo_attainments)) if all_clo_attainments else 0.0,
        "clos_meeting_target": sum(1 for a in all_clo_attainments if a >= target_attainment),
        "clos_below_target": sum(1 for a in all_clo_attainments if a < target_attainment)
    }

    return SemesterAggregation(
        semester_id=semester_id,
        semester_name=semester_name,
        course_count=len(course_attainments),
        student_count=total_students,
        overall_attainment=overall_attainment,
        course_results=course_results,
        clo_summary=clo_summary,
        trends={}
    )


@dataclass
class CohortAggregation:
    """
    Cohort-level aggregation result.

    Attributes:
        cohort_id: Cohort identifier (usually admission year)
        cohort_name: Cohort name (e.g., "Class of 2024")
        student_count: Number of students in cohort
        program_id: Program identifier
        overall_attainment: Overall cohort attainment
        plo_results: PLO-level attainments
        ga_results: GA-level attainments
        progression: Semester-by-semester progression
        at_risk_count: Students below threshold
    """
    cohort_id: int
    cohort_name: str
    student_count: int
    program_id: int
    overall_attainment: float
    plo_results: List[Dict] = field(default_factory=list)
    ga_results: List[Dict] = field(default_factory=list)
    progression: List[Dict] = field(default_factory=list)
    at_risk_count: int = 0


def aggregate_by_cohort(
    cohort_id: int,
    cohort_name: str,
    program_id: int,
    student_attainments: List[Dict],
    plo_data: List[Dict],
    target_attainment: float = 0.6
) -> CohortAggregation:
    """
    Aggregate attainment data by student cohort.

    Provides a cohort-level view of PLO and GA attainment,
    useful for program assessment and accreditation.

    Args:
        cohort_id: Cohort identifier
        cohort_name: Cohort name
        program_id: Program identifier
        student_attainments: List of individual student attainment data
            Each dict should have: student_id, plo_attainments (dict of plo_id -> value)
        plo_data: PLO metadata including GA mappings
        target_attainment: Target attainment level

    Returns:
        CohortAggregation: Cohort-level aggregated data

    Example:
        >>> students = [
        ...     {"student_id": 1, "plo_attainments": {1: 0.75, 2: 0.68}},
        ...     {"student_id": 2, "plo_attainments": {1: 0.82, 2: 0.71}}
        ... ]
        >>> plo_data = [
        ...     {"plo_id": 1, "plo_code": "PLO1", "name": "Problem Solving"},
        ...     {"plo_id": 2, "plo_code": "PLO2", "name": "Communication"}
        ... ]
        >>> cohort = aggregate_by_cohort(2024, "Class of 2024", 1, students, plo_data)
    """
    if not student_attainments:
        return CohortAggregation(
            cohort_id=cohort_id,
            cohort_name=cohort_name,
            student_count=0,
            program_id=program_id,
            overall_attainment=0.0,
            plo_results=[],
            ga_results=[],
            progression=[],
            at_risk_count=0
        )

    # Aggregate PLO attainments
    plo_aggregations: Dict[int, List[float]] = {}
    for student in student_attainments:
        plo_attainments = student.get("plo_attainments", {})
        for plo_id, attainment in plo_attainments.items():
            if plo_id not in plo_aggregations:
                plo_aggregations[plo_id] = []
            plo_aggregations[plo_id].append(attainment)

    # Calculate PLO-level results
    plo_results = []
    all_plo_attainments = []
    for plo in plo_data:
        plo_id = plo["plo_id"]
        if plo_id in plo_aggregations:
            attainments = plo_aggregations[plo_id]
            mean_attainment = float(np.mean(attainments))
            all_plo_attainments.append(mean_attainment)

            plo_results.append({
                "plo_id": plo_id,
                "plo_code": plo.get("plo_code"),
                "plo_name": plo.get("name"),
                "attainment": mean_attainment,
                "std": float(np.std(attainments)),
                "student_count": len(attainments),
                "students_meeting_target": sum(1 for a in attainments if a >= target_attainment),
                "meets_target": mean_attainment >= target_attainment
            })

    # Calculate overall cohort attainment
    overall_attainment = float(np.mean(all_plo_attainments)) if all_plo_attainments else 0.0

    # Count at-risk students (below target in majority of PLOs)
    at_risk_count = 0
    for student in student_attainments:
        plo_attainments = student.get("plo_attainments", {})
        below_target = sum(1 for a in plo_attainments.values() if a < target_attainment)
        if below_target > len(plo_attainments) / 2:
            at_risk_count += 1

    return CohortAggregation(
        cohort_id=cohort_id,
        cohort_name=cohort_name,
        student_count=len(student_attainments),
        program_id=program_id,
        overall_attainment=overall_attainment,
        plo_results=plo_results,
        ga_results=[],  # Would be calculated from PLO results with GA mappings
        progression=[],
        at_risk_count=at_risk_count
    )


def aggregate_program_attainment(
    program_id: int,
    program_name: str,
    cohort_results: List[CohortAggregation],
    target_attainment: float = 0.6
) -> Dict:
    """
    Aggregate attainment across cohorts for program-level view.

    Useful for program review and continuous improvement planning.

    Args:
        program_id: Program identifier
        program_name: Program name
        cohort_results: List of cohort aggregation results
        target_attainment: Target attainment level

    Returns:
        Dict: Program-level aggregated attainment data
    """
    if not cohort_results:
        return {
            "program_id": program_id,
            "program_name": program_name,
            "total_students": 0,
            "overall_attainment": 0.0,
            "cohort_count": 0,
            "cohort_summary": [],
            "trends": {}
        }

    total_students = sum(c.student_count for c in cohort_results)
    cohort_attainments = [(c.cohort_name, c.overall_attainment) for c in cohort_results]

    # Weight by student count
    weighted_sum = sum(c.overall_attainment * c.student_count for c in cohort_results)
    overall_attainment = weighted_sum / total_students if total_students > 0 else 0.0

    # Cohort summary
    cohort_summary = [
        {
            "cohort_id": c.cohort_id,
            "cohort_name": c.cohort_name,
            "student_count": c.student_count,
            "attainment": c.overall_attainment,
            "at_risk_count": c.at_risk_count,
            "meets_target": c.overall_attainment >= target_attainment
        }
        for c in cohort_results
    ]

    # Simple trend analysis
    attainment_values = [c.overall_attainment for c in cohort_results]
    if len(attainment_values) >= 2:
        trend_direction = "improving" if attainment_values[-1] > attainment_values[0] else (
            "declining" if attainment_values[-1] < attainment_values[0] else "stable"
        )
    else:
        trend_direction = "insufficient_data"

    return {
        "program_id": program_id,
        "program_name": program_name,
        "total_students": total_students,
        "overall_attainment": overall_attainment,
        "cohort_count": len(cohort_results),
        "cohort_summary": cohort_summary,
        "trends": {
            "direction": trend_direction,
            "first_cohort_attainment": attainment_values[0] if attainment_values else 0.0,
            "latest_cohort_attainment": attainment_values[-1] if attainment_values else 0.0
        }
    }
