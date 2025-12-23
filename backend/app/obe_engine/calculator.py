"""
OBE Attainment Calculator Module.

This module implements the core algorithms for calculating Outcome-Based
Education (OBE) attainment at all levels. The calculations follow
internationally recognized standards and methodologies.

Calculation Methodology:
    1. CLO Attainment: Weighted average of assessment scores
    2. PLO Attainment: Weighted aggregation of CLO attainments
    3. GA Attainment: Weighted aggregation of PLO attainments

Two primary methods are supported:
    - Direct Method: Based on assessment score averages
    - Threshold Method: Based on percentage of students meeting threshold

References:
    - ABET Engineering Accreditation Criteria
    - Washington Accord Graduate Attributes
    - Bloom's Taxonomy for Educational Objectives
    - Biggs & Tang Constructive Alignment

Author: OBE Analysis Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy import stats


class CalculationMethod(str, Enum):
    """
    Methods for calculating attainment.

    DIRECT: Uses average scores directly as attainment
    THRESHOLD: Uses percentage of students meeting threshold
    WEIGHTED_DIRECT: Weighted average considering assessment weights
    WEIGHTED_THRESHOLD: Weighted threshold with assessment contributions
    """
    DIRECT = "direct"
    THRESHOLD = "threshold"
    WEIGHTED_DIRECT = "weighted_direct"
    WEIGHTED_THRESHOLD = "weighted_threshold"


class AttainmentLevel(str, Enum):
    """Attainment level classification."""
    EXCELLENT = "excellent"       # >= 80%
    GOOD = "good"                # >= 70%
    SATISFACTORY = "satisfactory"  # >= 60%
    NEEDS_IMPROVEMENT = "needs_improvement"  # < 60%


@dataclass
class ScoreData:
    """
    Data structure for student scores on an assessment.

    Attributes:
        student_id: Student identifier
        score: Raw score achieved
        max_score: Maximum possible score
        percentage: Score as percentage (0-100)
        is_valid: Whether the score should be included
    """
    student_id: int
    score: float
    max_score: float
    percentage: float = field(init=False)
    is_valid: bool = True

    def __post_init__(self):
        """Calculate percentage from score and max_score."""
        if self.max_score > 0:
            self.percentage = (self.score / self.max_score) * 100
        else:
            self.percentage = 0.0


@dataclass
class AssessmentData:
    """
    Data structure for assessment with CLO mappings.

    Attributes:
        assessment_id: Assessment identifier
        name: Assessment name
        weight: Weight in course grade (0-1)
        max_score: Maximum possible score
        clo_mappings: Mapping of CLO IDs to contribution weights
        scores: List of student scores
    """
    assessment_id: int
    name: str
    weight: float
    max_score: float
    clo_mappings: Dict[int, float]  # clo_id -> weight
    scores: List[ScoreData] = field(default_factory=list)


@dataclass
class CLOData:
    """
    Data structure for Course Learning Outcome.

    Attributes:
        clo_id: CLO identifier
        code: CLO code (e.g., "CLO1")
        name: CLO name
        target_attainment: Target attainment level (0-1)
        plo_mappings: Mapping of PLO IDs to contribution weights
    """
    clo_id: int
    code: str
    name: str
    target_attainment: float = 0.6
    plo_mappings: Dict[int, float] = field(default_factory=dict)


@dataclass
class AttainmentResult:
    """
    Result of attainment calculation.

    Attributes:
        outcome_id: ID of the outcome (CLO, PLO, or GA)
        outcome_code: Code of the outcome
        outcome_type: Type (CLO, PLO, GA)
        attainment_value: Calculated attainment (0-1)
        target_value: Target attainment (0-1)
        level: Attainment level classification
        student_count: Number of students
        passing_count: Students meeting threshold
        statistics: Statistical measures
    """
    outcome_id: int
    outcome_code: str
    outcome_type: str
    attainment_value: float
    target_value: float
    level: AttainmentLevel
    student_count: int = 0
    passing_count: int = 0
    statistics: Dict = field(default_factory=dict)

    @property
    def is_target_met(self) -> bool:
        """Check if target attainment is met."""
        return self.attainment_value >= self.target_value

    @property
    def gap(self) -> float:
        """Calculate gap from target."""
        return max(0, self.target_value - self.attainment_value)


class OBECalculator:
    """
    Main class for OBE attainment calculations.

    This class provides comprehensive methods for calculating
    attainment at all levels (CLO, PLO, GA) using various
    calculation methodologies.

    Attributes:
        method: Calculation method to use
        threshold: Threshold for passing (as percentage)
        excellent_threshold: Threshold for excellent (0-1)
        good_threshold: Threshold for good (0-1)
        satisfactory_threshold: Threshold for satisfactory (0-1)

    Example:
        >>> calculator = OBECalculator(method=CalculationMethod.WEIGHTED_DIRECT)
        >>> result = calculator.calculate_clo_attainment(clo_data, assessments)
        >>> print(f"CLO1 Attainment: {result.attainment_value:.2%}")
    """

    def __init__(
        self,
        method: CalculationMethod = CalculationMethod.WEIGHTED_DIRECT,
        threshold: float = 60.0,
        excellent_threshold: float = 0.8,
        good_threshold: float = 0.7,
        satisfactory_threshold: float = 0.6
    ):
        """
        Initialize the OBE Calculator.

        Args:
            method: Calculation method to use
            threshold: Threshold percentage for passing (0-100)
            excellent_threshold: Threshold for excellent attainment (0-1)
            good_threshold: Threshold for good attainment (0-1)
            satisfactory_threshold: Threshold for satisfactory attainment (0-1)
        """
        self.method = method
        self.threshold = threshold
        self.excellent_threshold = excellent_threshold
        self.good_threshold = good_threshold
        self.satisfactory_threshold = satisfactory_threshold

    def classify_attainment(self, value: float) -> AttainmentLevel:
        """
        Classify attainment value into a level.

        Args:
            value: Attainment value (0-1)

        Returns:
            AttainmentLevel: Classification of attainment
        """
        if value >= self.excellent_threshold:
            return AttainmentLevel.EXCELLENT
        elif value >= self.good_threshold:
            return AttainmentLevel.GOOD
        elif value >= self.satisfactory_threshold:
            return AttainmentLevel.SATISFACTORY
        else:
            return AttainmentLevel.NEEDS_IMPROVEMENT

    def calculate_statistics(self, scores: List[float]) -> Dict:
        """
        Calculate statistical measures for a set of scores.

        Args:
            scores: List of score values

        Returns:
            Dict: Statistical measures including mean, std, min, max, etc.
        """
        if not scores:
            return {
                "count": 0,
                "mean": 0.0,
                "std": 0.0,
                "min": 0.0,
                "max": 0.0,
                "median": 0.0,
                "q1": 0.0,
                "q3": 0.0,
                "skewness": 0.0,
                "kurtosis": 0.0
            }

        arr = np.array(scores)
        return {
            "count": len(scores),
            "mean": float(np.mean(arr)),
            "std": float(np.std(arr)),
            "min": float(np.min(arr)),
            "max": float(np.max(arr)),
            "median": float(np.median(arr)),
            "q1": float(np.percentile(arr, 25)),
            "q3": float(np.percentile(arr, 75)),
            "skewness": float(stats.skew(arr)) if len(arr) > 2 else 0.0,
            "kurtosis": float(stats.kurtosis(arr)) if len(arr) > 3 else 0.0
        }

    def calculate_clo_attainment(
        self,
        clo: CLOData,
        assessments: List[AssessmentData]
    ) -> AttainmentResult:
        """
        Calculate attainment for a single Course Learning Outcome.

        This method aggregates scores from all assessments that map
        to the given CLO, weighted by their contribution.

        Formula (Direct Method):
            CLO_Attainment = Σ(Assessment_Score × Assessment_Weight × CLO_Weight) /
                            Σ(Max_Score × Assessment_Weight × CLO_Weight)

        Formula (Threshold Method):
            CLO_Attainment = Students_Above_Threshold / Total_Students

        Args:
            clo: CLO data with mappings
            assessments: List of assessment data with scores

        Returns:
            AttainmentResult: Calculated attainment with statistics
        """
        # Collect all scores contributing to this CLO
        student_scores: Dict[int, List[Tuple[float, float]]] = {}  # student_id -> [(score, weight)]
        total_weight = 0.0

        for assessment in assessments:
            # Check if this assessment maps to the CLO
            if clo.clo_id not in assessment.clo_mappings:
                continue

            clo_weight = assessment.clo_mappings[clo.clo_id]
            combined_weight = assessment.weight * clo_weight
            total_weight += combined_weight

            for score_data in assessment.scores:
                if not score_data.is_valid:
                    continue

                if score_data.student_id not in student_scores:
                    student_scores[score_data.student_id] = []

                # Normalize score to 0-1 scale
                normalized_score = score_data.score / score_data.max_score if score_data.max_score > 0 else 0
                student_scores[score_data.student_id].append((normalized_score, combined_weight))

        # Calculate attainment based on method
        if not student_scores:
            return AttainmentResult(
                outcome_id=clo.clo_id,
                outcome_code=clo.code,
                outcome_type="CLO",
                attainment_value=0.0,
                target_value=clo.target_attainment,
                level=AttainmentLevel.NEEDS_IMPROVEMENT,
                student_count=0,
                passing_count=0,
                statistics=self.calculate_statistics([])
            )

        # Calculate individual student attainments
        student_attainments: List[float] = []
        for student_id, scores_weights in student_scores.items():
            if self.method in [CalculationMethod.DIRECT, CalculationMethod.WEIGHTED_DIRECT]:
                # Weighted average method
                weighted_sum = sum(score * weight for score, weight in scores_weights)
                weight_sum = sum(weight for _, weight in scores_weights)
                if weight_sum > 0:
                    student_attainment = weighted_sum / weight_sum
                else:
                    student_attainment = 0.0
            else:
                # Simple average for threshold method
                student_attainment = np.mean([s for s, _ in scores_weights])

            student_attainments.append(student_attainment)

        # Calculate overall CLO attainment
        if self.method in [CalculationMethod.THRESHOLD, CalculationMethod.WEIGHTED_THRESHOLD]:
            # Threshold method: percentage of students meeting threshold
            threshold_normalized = self.threshold / 100.0
            passing_count = sum(1 for a in student_attainments if a >= threshold_normalized)
            attainment_value = passing_count / len(student_attainments)
        else:
            # Direct method: average of student attainments
            attainment_value = np.mean(student_attainments)
            passing_count = sum(1 for a in student_attainments if a >= clo.target_attainment)

        # Calculate statistics
        statistics = self.calculate_statistics(student_attainments)

        return AttainmentResult(
            outcome_id=clo.clo_id,
            outcome_code=clo.code,
            outcome_type="CLO",
            attainment_value=float(attainment_value),
            target_value=clo.target_attainment,
            level=self.classify_attainment(attainment_value),
            student_count=len(student_attainments),
            passing_count=passing_count,
            statistics=statistics
        )

    def calculate_multiple_clo_attainment(
        self,
        clos: List[CLOData],
        assessments: List[AssessmentData]
    ) -> List[AttainmentResult]:
        """
        Calculate attainment for multiple CLOs.

        Args:
            clos: List of CLO data
            assessments: List of assessment data

        Returns:
            List[AttainmentResult]: Attainment results for each CLO
        """
        results = []
        for clo in clos:
            result = self.calculate_clo_attainment(clo, assessments)
            results.append(result)
        return results

    def calculate_plo_attainment(
        self,
        plo_id: int,
        plo_code: str,
        target_attainment: float,
        clo_results: List[AttainmentResult],
        clo_plo_mappings: Dict[int, float]
    ) -> AttainmentResult:
        """
        Calculate attainment for a Program Learning Outcome.

        PLO attainment is calculated by aggregating CLO attainments
        weighted by their contribution to the PLO.

        Formula:
            PLO_Attainment = Σ(CLO_Attainment × CLO_PLO_Weight) / Σ(CLO_PLO_Weight)

        Args:
            plo_id: PLO identifier
            plo_code: PLO code (e.g., "PLO1")
            target_attainment: Target attainment level
            clo_results: List of CLO attainment results
            clo_plo_mappings: Mapping of CLO IDs to contribution weights

        Returns:
            AttainmentResult: PLO attainment with statistics
        """
        weighted_sum = 0.0
        total_weight = 0.0
        contributing_clos = []

        for clo_result in clo_results:
            if clo_result.outcome_id in clo_plo_mappings:
                weight = clo_plo_mappings[clo_result.outcome_id]
                weighted_sum += clo_result.attainment_value * weight
                total_weight += weight
                contributing_clos.append({
                    "clo_id": clo_result.outcome_id,
                    "clo_code": clo_result.outcome_code,
                    "attainment": clo_result.attainment_value,
                    "weight": weight
                })

        if total_weight > 0:
            attainment_value = weighted_sum / total_weight
        else:
            attainment_value = 0.0

        # Aggregate statistics
        clo_attainments = [c["attainment"] for c in contributing_clos]
        statistics = self.calculate_statistics(clo_attainments)
        statistics["contributing_clos"] = contributing_clos

        return AttainmentResult(
            outcome_id=plo_id,
            outcome_code=plo_code,
            outcome_type="PLO",
            attainment_value=attainment_value,
            target_value=target_attainment,
            level=self.classify_attainment(attainment_value),
            student_count=max((r.student_count for r in clo_results), default=0),
            passing_count=sum(1 for c in contributing_clos if c["attainment"] >= target_attainment),
            statistics=statistics
        )

    def calculate_ga_attainment(
        self,
        ga_id: int,
        ga_code: str,
        target_attainment: float,
        plo_results: List[AttainmentResult],
        plo_ga_mappings: Dict[int, float]
    ) -> AttainmentResult:
        """
        Calculate attainment for a Graduate Attribute.

        GA attainment is calculated by aggregating PLO attainments
        weighted by their contribution to the GA.

        Formula:
            GA_Attainment = Σ(PLO_Attainment × PLO_GA_Weight) / Σ(PLO_GA_Weight)

        Args:
            ga_id: GA identifier
            ga_code: GA code (e.g., "GA1")
            target_attainment: Target attainment level
            plo_results: List of PLO attainment results
            plo_ga_mappings: Mapping of PLO IDs to contribution weights

        Returns:
            AttainmentResult: GA attainment with statistics
        """
        weighted_sum = 0.0
        total_weight = 0.0
        contributing_plos = []

        for plo_result in plo_results:
            if plo_result.outcome_id in plo_ga_mappings:
                weight = plo_ga_mappings[plo_result.outcome_id]
                weighted_sum += plo_result.attainment_value * weight
                total_weight += weight
                contributing_plos.append({
                    "plo_id": plo_result.outcome_id,
                    "plo_code": plo_result.outcome_code,
                    "attainment": plo_result.attainment_value,
                    "weight": weight
                })

        if total_weight > 0:
            attainment_value = weighted_sum / total_weight
        else:
            attainment_value = 0.0

        # Aggregate statistics
        plo_attainments = [p["attainment"] for p in contributing_plos]
        statistics = self.calculate_statistics(plo_attainments)
        statistics["contributing_plos"] = contributing_plos

        return AttainmentResult(
            outcome_id=ga_id,
            outcome_code=ga_code,
            outcome_type="GA",
            attainment_value=attainment_value,
            target_value=target_attainment,
            level=self.classify_attainment(attainment_value),
            student_count=max((r.student_count for r in plo_results), default=0),
            passing_count=sum(1 for p in contributing_plos if p["attainment"] >= target_attainment),
            statistics=statistics
        )


# =============================================================================
# Convenience Functions
# =============================================================================


def calculate_clo_attainment(
    clo: CLOData,
    assessments: List[AssessmentData],
    method: CalculationMethod = CalculationMethod.WEIGHTED_DIRECT,
    threshold: float = 60.0
) -> AttainmentResult:
    """
    Convenience function for CLO attainment calculation.

    Args:
        clo: CLO data
        assessments: Assessment data with scores
        method: Calculation method
        threshold: Passing threshold

    Returns:
        AttainmentResult: CLO attainment result
    """
    calculator = OBECalculator(method=method, threshold=threshold)
    return calculator.calculate_clo_attainment(clo, assessments)


def calculate_plo_attainment(
    plo_id: int,
    plo_code: str,
    target: float,
    clo_results: List[AttainmentResult],
    mappings: Dict[int, float]
) -> AttainmentResult:
    """
    Convenience function for PLO attainment calculation.

    Args:
        plo_id: PLO identifier
        plo_code: PLO code
        target: Target attainment
        clo_results: CLO attainment results
        mappings: CLO-PLO mappings

    Returns:
        AttainmentResult: PLO attainment result
    """
    calculator = OBECalculator()
    return calculator.calculate_plo_attainment(
        plo_id, plo_code, target, clo_results, mappings
    )


def calculate_ga_attainment(
    ga_id: int,
    ga_code: str,
    target: float,
    plo_results: List[AttainmentResult],
    mappings: Dict[int, float]
) -> AttainmentResult:
    """
    Convenience function for GA attainment calculation.

    Args:
        ga_id: GA identifier
        ga_code: GA code
        target: Target attainment
        plo_results: PLO attainment results
        mappings: PLO-GA mappings

    Returns:
        AttainmentResult: GA attainment result
    """
    calculator = OBECalculator()
    return calculator.calculate_ga_attainment(
        ga_id, ga_code, target, plo_results, mappings
    )
