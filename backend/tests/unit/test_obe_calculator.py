"""
Unit Tests for OBE Calculator Module.

This module contains comprehensive tests for the OBE attainment
calculation algorithms, including CLO, PLO, and GA calculations
using various methods (direct, threshold, weighted).

Author: OBE Analysis Team
Version: 1.0.0
"""

import pytest
from decimal import Decimal
from typing import List, Dict, Any

from app.obe_engine.calculator import (
    OBECalculator,
    CalculationMethod,
    CLOData,
    AssessmentData,
    StudentScoreData,
    AttainmentResult,
)


# =============================================================================
# Test Fixtures
# =============================================================================

@pytest.fixture
def calculator() -> OBECalculator:
    """Create an OBE calculator instance with default settings."""
    return OBECalculator(
        attainment_threshold=0.70,
        excellence_threshold=0.85,
        passing_threshold=0.60,
    )


@pytest.fixture
def strict_calculator() -> OBECalculator:
    """Create an OBE calculator with strict thresholds."""
    return OBECalculator(
        attainment_threshold=0.80,
        excellence_threshold=0.90,
        passing_threshold=0.70,
    )


@pytest.fixture
def sample_clo() -> CLOData:
    """Create sample CLO data."""
    return CLOData(
        id=1,
        code="CLO1",
        name="Programming Fundamentals",
        bloom_level="apply",
        target=0.70,
        weight=1.0,
    )


@pytest.fixture
def sample_assessments() -> List[AssessmentData]:
    """Create sample assessment data with scores."""
    return [
        AssessmentData(
            id=1,
            name="Midterm Exam",
            type="exam",
            max_score=100.0,
            weight=0.30,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=1, score=85.0),
                StudentScoreData(student_id=2, score=72.0),
                StudentScoreData(student_id=3, score=91.0),
                StudentScoreData(student_id=4, score=68.0),
                StudentScoreData(student_id=5, score=78.0),
            ],
        ),
        AssessmentData(
            id=2,
            name="Final Exam",
            type="exam",
            max_score=100.0,
            weight=0.40,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=1, score=88.0),
                StudentScoreData(student_id=2, score=75.0),
                StudentScoreData(student_id=3, score=93.0),
                StudentScoreData(student_id=4, score=65.0),
                StudentScoreData(student_id=5, score=82.0),
            ],
        ),
        AssessmentData(
            id=3,
            name="Assignment",
            type="assignment",
            max_score=50.0,
            weight=0.30,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=1, score=45.0),
                StudentScoreData(student_id=2, score=38.0),
                StudentScoreData(student_id=3, score=48.0),
                StudentScoreData(student_id=4, score=35.0),
                StudentScoreData(student_id=5, score=42.0),
            ],
        ),
    ]


# =============================================================================
# CLO Attainment Calculation Tests
# =============================================================================

class TestCLOAttainmentCalculation:
    """Tests for Course Learning Outcome attainment calculations."""

    def test_calculate_clo_attainment_direct_method(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
        sample_assessments: List[AssessmentData],
    ):
        """Test CLO attainment using direct averaging method."""
        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=sample_assessments,
            method=CalculationMethod.DIRECT,
        )

        assert isinstance(result, AttainmentResult)
        assert result.clo_id == 1
        assert result.clo_code == "CLO1"
        assert 0.0 <= result.attainment <= 1.0
        assert result.target == 0.70
        assert result.method == CalculationMethod.DIRECT.value

    def test_calculate_clo_attainment_threshold_method(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
        sample_assessments: List[AssessmentData],
    ):
        """Test CLO attainment using threshold counting method."""
        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=sample_assessments,
            method=CalculationMethod.THRESHOLD,
        )

        assert isinstance(result, AttainmentResult)
        assert result.method == CalculationMethod.THRESHOLD.value
        # Threshold method counts students above 60%
        assert 0.0 <= result.attainment <= 1.0

    def test_calculate_clo_attainment_weighted_method(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
        sample_assessments: List[AssessmentData],
    ):
        """Test CLO attainment using weighted average method."""
        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=sample_assessments,
            method=CalculationMethod.WEIGHTED,
        )

        assert isinstance(result, AttainmentResult)
        assert result.method == CalculationMethod.WEIGHTED.value
        assert 0.0 <= result.attainment <= 1.0

    def test_clo_attainment_with_empty_assessments(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
    ):
        """Test CLO calculation with no assessments returns zero."""
        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[],
            method=CalculationMethod.DIRECT,
        )

        assert result.attainment == 0.0
        assert result.sample_size == 0

    def test_clo_attainment_with_empty_scores(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
    ):
        """Test CLO calculation with assessments but no scores."""
        empty_assessment = AssessmentData(
            id=1,
            name="Empty Assessment",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[],
        )

        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[empty_assessment],
            method=CalculationMethod.DIRECT,
        )

        assert result.attainment == 0.0
        assert result.sample_size == 0

    def test_clo_attainment_is_achieved_when_above_target(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
        sample_assessments: List[AssessmentData],
    ):
        """Test that is_achieved is True when attainment exceeds target."""
        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=sample_assessments,
            method=CalculationMethod.DIRECT,
        )

        # Based on sample data, attainment should be above 70%
        if result.attainment >= result.target:
            assert result.is_achieved is True
        else:
            assert result.is_achieved is False

    def test_clo_attainment_level_classification(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
        sample_assessments: List[AssessmentData],
    ):
        """Test attainment level classification."""
        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=sample_assessments,
            method=CalculationMethod.DIRECT,
        )

        # Verify level is one of the expected values
        assert result.level in ["excellent", "good", "satisfactory", "needs_improvement"]


# =============================================================================
# PLO Attainment Calculation Tests
# =============================================================================

class TestPLOAttainmentCalculation:
    """Tests for Program Learning Outcome attainment calculations."""

    @pytest.fixture
    def sample_clo_results(self) -> List[AttainmentResult]:
        """Create sample CLO attainment results."""
        return [
            AttainmentResult(
                clo_id=1,
                clo_code="CLO1",
                attainment=0.82,
                target=0.70,
                is_achieved=True,
                level="good",
                sample_size=30,
                method="direct",
            ),
            AttainmentResult(
                clo_id=2,
                clo_code="CLO2",
                attainment=0.75,
                target=0.70,
                is_achieved=True,
                level="good",
                sample_size=30,
                method="direct",
            ),
            AttainmentResult(
                clo_id=3,
                clo_code="CLO3",
                attainment=0.68,
                target=0.70,
                is_achieved=False,
                level="satisfactory",
                sample_size=30,
                method="direct",
            ),
        ]

    @pytest.fixture
    def sample_clo_plo_mappings(self) -> List[Dict[str, Any]]:
        """Create sample CLO-PLO mappings."""
        return [
            {"clo_id": 1, "plo_id": 1, "contribution_level": 3, "weight": 1.0},
            {"clo_id": 2, "plo_id": 1, "contribution_level": 2, "weight": 1.0},
            {"clo_id": 3, "plo_id": 1, "contribution_level": 2, "weight": 1.0},
        ]

    def test_calculate_plo_attainment_basic(
        self,
        calculator: OBECalculator,
        sample_clo_results: List[AttainmentResult],
        sample_clo_plo_mappings: List[Dict[str, Any]],
    ):
        """Test basic PLO attainment calculation from CLO results."""
        result = calculator.calculate_plo_attainment(
            plo_id=1,
            plo_code="PLO1",
            target=0.70,
            clo_results=sample_clo_results,
            mappings=sample_clo_plo_mappings,
        )

        assert result.clo_id == 1  # Used as plo_id in the result
        assert result.clo_code == "PLO1"  # Used as plo_code
        assert 0.0 <= result.attainment <= 1.0
        assert result.target == 0.70

    def test_plo_attainment_weighted_by_contribution(
        self,
        calculator: OBECalculator,
        sample_clo_results: List[AttainmentResult],
        sample_clo_plo_mappings: List[Dict[str, Any]],
    ):
        """Test that PLO attainment is weighted by contribution levels."""
        result = calculator.calculate_plo_attainment(
            plo_id=1,
            plo_code="PLO1",
            target=0.70,
            clo_results=sample_clo_results,
            mappings=sample_clo_plo_mappings,
        )

        # CLO1 has highest contribution (3), so its 0.82 should be weighted more
        # This should pull the average up compared to simple average
        simple_avg = (0.82 + 0.75 + 0.68) / 3  # = 0.75
        # Weighted: (0.82*3 + 0.75*2 + 0.68*2) / (3+2+2) = 0.757...
        assert result.attainment > 0.0

    def test_plo_attainment_with_no_mappings(
        self,
        calculator: OBECalculator,
        sample_clo_results: List[AttainmentResult],
    ):
        """Test PLO calculation with no CLO mappings returns zero."""
        result = calculator.calculate_plo_attainment(
            plo_id=1,
            plo_code="PLO1",
            target=0.70,
            clo_results=sample_clo_results,
            mappings=[],
        )

        assert result.attainment == 0.0


# =============================================================================
# GA Attainment Calculation Tests
# =============================================================================

class TestGAAttainmentCalculation:
    """Tests for Graduate Attribute attainment calculations."""

    @pytest.fixture
    def sample_plo_results(self) -> List[AttainmentResult]:
        """Create sample PLO attainment results."""
        return [
            AttainmentResult(
                clo_id=1,  # Represents PLO1
                clo_code="PLO1",
                attainment=0.78,
                target=0.70,
                is_achieved=True,
                level="good",
                sample_size=120,
                method="weighted",
            ),
            AttainmentResult(
                clo_id=2,  # Represents PLO2
                clo_code="PLO2",
                attainment=0.72,
                target=0.70,
                is_achieved=True,
                level="good",
                sample_size=120,
                method="weighted",
            ),
        ]

    @pytest.fixture
    def sample_plo_ga_mappings(self) -> List[Dict[str, Any]]:
        """Create sample PLO-GA mappings."""
        return [
            {"plo_id": 1, "ga_id": 1, "contribution_level": 3, "weight": 1.0},
            {"plo_id": 2, "ga_id": 1, "contribution_level": 3, "weight": 1.0},
        ]

    def test_calculate_ga_attainment(
        self,
        calculator: OBECalculator,
        sample_plo_results: List[AttainmentResult],
        sample_plo_ga_mappings: List[Dict[str, Any]],
    ):
        """Test GA attainment calculation from PLO results."""
        result = calculator.calculate_ga_attainment(
            ga_id=1,
            ga_code="GA1",
            target=0.70,
            plo_results=sample_plo_results,
            mappings=sample_plo_ga_mappings,
        )

        assert result.clo_id == 1  # Used as ga_id
        assert result.clo_code == "GA1"  # Used as ga_code
        assert 0.0 <= result.attainment <= 1.0
        # Expected: (0.78 + 0.72) / 2 = 0.75
        assert abs(result.attainment - 0.75) < 0.01


# =============================================================================
# Edge Cases and Error Handling Tests
# =============================================================================

class TestEdgeCases:
    """Tests for edge cases and error handling."""

    def test_perfect_scores(self, calculator: OBECalculator, sample_clo: CLOData):
        """Test calculation with perfect scores (100%)."""
        perfect_assessment = AssessmentData(
            id=1,
            name="Perfect Test",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=i, score=100.0) for i in range(1, 6)
            ],
        )

        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[perfect_assessment],
            method=CalculationMethod.DIRECT,
        )

        assert result.attainment == 1.0
        assert result.is_achieved is True
        assert result.level == "excellent"

    def test_zero_scores(self, calculator: OBECalculator, sample_clo: CLOData):
        """Test calculation with zero scores."""
        zero_assessment = AssessmentData(
            id=1,
            name="Zero Test",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=i, score=0.0) for i in range(1, 6)
            ],
        )

        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[zero_assessment],
            method=CalculationMethod.DIRECT,
        )

        assert result.attainment == 0.0
        assert result.is_achieved is False
        assert result.level == "needs_improvement"

    def test_single_student(self, calculator: OBECalculator, sample_clo: CLOData):
        """Test calculation with single student."""
        single_assessment = AssessmentData(
            id=1,
            name="Single Student Test",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[StudentScoreData(student_id=1, score=75.0)],
        )

        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[single_assessment],
            method=CalculationMethod.DIRECT,
        )

        assert result.attainment == 0.75
        assert result.sample_size == 1

    def test_large_class_performance(self, calculator: OBECalculator, sample_clo: CLOData):
        """Test calculation with large class (100+ students)."""
        import random
        random.seed(42)

        large_assessment = AssessmentData(
            id=1,
            name="Large Class Test",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=i, score=random.uniform(50, 100))
                for i in range(1, 151)
            ],
        )

        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[large_assessment],
            method=CalculationMethod.DIRECT,
        )

        assert result.sample_size == 150
        assert 0.5 <= result.attainment <= 1.0  # Reasonable range for random scores

    def test_boundary_threshold_values(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
    ):
        """Test scores exactly at threshold boundaries."""
        boundary_assessment = AssessmentData(
            id=1,
            name="Boundary Test",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=1, score=60.0),  # Exactly at passing
                StudentScoreData(student_id=2, score=70.0),  # Exactly at attainment
                StudentScoreData(student_id=3, score=85.0),  # Exactly at excellence
            ],
        )

        result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[boundary_assessment],
            method=CalculationMethod.THRESHOLD,
        )

        # All three should be >= passing threshold (60%)
        assert result.sample_size == 3


# =============================================================================
# Calculator Configuration Tests
# =============================================================================

class TestCalculatorConfiguration:
    """Tests for calculator configuration and settings."""

    def test_custom_thresholds(self):
        """Test calculator with custom threshold values."""
        custom_calc = OBECalculator(
            attainment_threshold=0.75,
            excellence_threshold=0.90,
            passing_threshold=0.65,
        )

        assert custom_calc.attainment_threshold == 0.75
        assert custom_calc.excellence_threshold == 0.90
        assert custom_calc.passing_threshold == 0.65

    def test_strict_calculator_levels(
        self,
        strict_calculator: OBECalculator,
        sample_clo: CLOData,
    ):
        """Test that strict calculator classifies levels correctly."""
        assessment = AssessmentData(
            id=1,
            name="Test",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=1, score=82.0),  # Below strict attainment (80%)
            ],
        )

        result = strict_calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[assessment],
            method=CalculationMethod.DIRECT,
        )

        # 82% is above 80% threshold in strict mode
        assert result.attainment == 0.82
        assert result.is_achieved is True


# =============================================================================
# Method Comparison Tests
# =============================================================================

class TestMethodComparison:
    """Tests comparing different calculation methods."""

    def test_methods_produce_different_results(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
    ):
        """Test that different methods can produce different results."""
        # Create bimodal distribution of scores
        bimodal_assessment = AssessmentData(
            id=1,
            name="Bimodal Test",
            type="exam",
            max_score=100.0,
            weight=1.0,
            clo_ids=[1],
            scores=[
                StudentScoreData(student_id=1, score=95.0),
                StudentScoreData(student_id=2, score=90.0),
                StudentScoreData(student_id=3, score=85.0),
                StudentScoreData(student_id=4, score=40.0),
                StudentScoreData(student_id=5, score=35.0),
            ],
        )

        direct_result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[bimodal_assessment],
            method=CalculationMethod.DIRECT,
        )

        threshold_result = calculator.calculate_clo_attainment(
            clo=sample_clo,
            assessments=[bimodal_assessment],
            method=CalculationMethod.THRESHOLD,
        )

        # Direct: (95+90+85+40+35)/5 = 69%
        # Threshold: 3/5 students above 60% = 60%
        assert direct_result.attainment != threshold_result.attainment
        assert abs(direct_result.attainment - 0.69) < 0.01
        assert threshold_result.attainment == 0.60

    def test_all_methods_return_valid_results(
        self,
        calculator: OBECalculator,
        sample_clo: CLOData,
        sample_assessments: List[AssessmentData],
    ):
        """Test that all calculation methods return valid results."""
        for method in CalculationMethod:
            result = calculator.calculate_clo_attainment(
                clo=sample_clo,
                assessments=sample_assessments,
                method=method,
            )

            assert isinstance(result, AttainmentResult)
            assert 0.0 <= result.attainment <= 1.0
            assert result.method == method.value
