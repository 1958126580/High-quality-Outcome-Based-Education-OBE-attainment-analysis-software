"""
OBE Calculation Engine for Attainment Analysis.

This package provides the core algorithms for calculating
Outcome-Based Education attainment at all levels:
    - CLO (Course Learning Outcome) Attainment
    - PLO (Program Learning Outcome) Attainment
    - GA (Graduate Attribute) Attainment

The engine implements standard OBE calculation methods based on
internationally recognized frameworks including ABET and the
Washington Accord.

Modules:
    - calculator: Core attainment calculation algorithms
    - statistics: Statistical analysis functions
    - aggregator: Multi-level attainment aggregation
    - validator: Data validation utilities
    - reporter: Report generation utilities

Author: OBE Analysis Team
Version: 1.0.0
"""

from app.obe_engine.calculator import (
    OBECalculator,
    calculate_clo_attainment,
    calculate_plo_attainment,
    calculate_ga_attainment,
)
from app.obe_engine.statistics import (
    calculate_statistics,
    calculate_percentile,
    calculate_distribution,
)
from app.obe_engine.aggregator import (
    aggregate_clo_to_plo,
    aggregate_plo_to_ga,
    aggregate_by_semester,
    aggregate_by_cohort,
)

__all__ = [
    # Calculator
    "OBECalculator",
    "calculate_clo_attainment",
    "calculate_plo_attainment",
    "calculate_ga_attainment",
    # Statistics
    "calculate_statistics",
    "calculate_percentile",
    "calculate_distribution",
    # Aggregator
    "aggregate_clo_to_plo",
    "aggregate_plo_to_ga",
    "aggregate_by_semester",
    "aggregate_by_cohort",
]
