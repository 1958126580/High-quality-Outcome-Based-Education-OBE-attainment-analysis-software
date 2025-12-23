"""
Statistical Analysis Module for OBE Attainment.

This module provides comprehensive statistical analysis functions
for OBE attainment data, including:
    - Descriptive statistics
    - Distribution analysis
    - Percentile calculations
    - Correlation analysis
    - Trend detection

The statistical methods support both course-level and program-level
analysis to identify patterns and areas for improvement.

Author: OBE Analysis Team
Version: 1.0.0
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import numpy as np
from scipy import stats as scipy_stats


@dataclass
class DescriptiveStatistics:
    """
    Descriptive statistics for a dataset.

    Attributes:
        count: Number of observations
        mean: Arithmetic mean
        std: Standard deviation
        variance: Variance
        min: Minimum value
        max: Maximum value
        range: Range (max - min)
        median: Median value
        mode: Mode (most frequent value)
        q1: First quartile (25th percentile)
        q2: Second quartile (50th percentile)
        q3: Third quartile (75th percentile)
        iqr: Interquartile range (Q3 - Q1)
        skewness: Measure of asymmetry
        kurtosis: Measure of tailedness
        cv: Coefficient of variation
    """
    count: int
    mean: float
    std: float
    variance: float
    min: float
    max: float
    range: float
    median: float
    mode: Optional[float]
    q1: float
    q2: float
    q3: float
    iqr: float
    skewness: float
    kurtosis: float
    cv: float  # Coefficient of variation

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "count": self.count,
            "mean": self.mean,
            "std": self.std,
            "variance": self.variance,
            "min": self.min,
            "max": self.max,
            "range": self.range,
            "median": self.median,
            "mode": self.mode,
            "q1": self.q1,
            "q2": self.q2,
            "q3": self.q3,
            "iqr": self.iqr,
            "skewness": self.skewness,
            "kurtosis": self.kurtosis,
            "cv": self.cv
        }


@dataclass
class DistributionAnalysis:
    """
    Distribution analysis results.

    Attributes:
        histogram: Histogram data (counts per bin)
        bin_edges: Bin edges for histogram
        is_normal: Whether distribution appears normal
        normality_p_value: P-value from normality test
        distribution_type: Detected distribution type
        percentiles: Dictionary of key percentiles
    """
    histogram: List[int]
    bin_edges: List[float]
    is_normal: bool
    normality_p_value: float
    distribution_type: str
    percentiles: Dict[int, float] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "histogram": self.histogram,
            "bin_edges": self.bin_edges,
            "is_normal": self.is_normal,
            "normality_p_value": self.normality_p_value,
            "distribution_type": self.distribution_type,
            "percentiles": self.percentiles
        }


@dataclass
class AttainmentDistribution:
    """
    Distribution of attainment levels.

    Attributes:
        excellent_count: Students with excellent attainment
        good_count: Students with good attainment
        satisfactory_count: Students with satisfactory attainment
        needs_improvement_count: Students needing improvement
        total_count: Total number of students
    """
    excellent_count: int
    good_count: int
    satisfactory_count: int
    needs_improvement_count: int
    total_count: int

    @property
    def excellent_percentage(self) -> float:
        """Percentage with excellent attainment."""
        return (self.excellent_count / self.total_count * 100) if self.total_count > 0 else 0.0

    @property
    def good_percentage(self) -> float:
        """Percentage with good attainment."""
        return (self.good_count / self.total_count * 100) if self.total_count > 0 else 0.0

    @property
    def satisfactory_percentage(self) -> float:
        """Percentage with satisfactory attainment."""
        return (self.satisfactory_count / self.total_count * 100) if self.total_count > 0 else 0.0

    @property
    def needs_improvement_percentage(self) -> float:
        """Percentage needing improvement."""
        return (self.needs_improvement_count / self.total_count * 100) if self.total_count > 0 else 0.0

    @property
    def passing_percentage(self) -> float:
        """Percentage passing (satisfactory or better)."""
        passing = self.excellent_count + self.good_count + self.satisfactory_count
        return (passing / self.total_count * 100) if self.total_count > 0 else 0.0

    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "excellent": {
                "count": self.excellent_count,
                "percentage": self.excellent_percentage
            },
            "good": {
                "count": self.good_count,
                "percentage": self.good_percentage
            },
            "satisfactory": {
                "count": self.satisfactory_count,
                "percentage": self.satisfactory_percentage
            },
            "needs_improvement": {
                "count": self.needs_improvement_count,
                "percentage": self.needs_improvement_percentage
            },
            "total": self.total_count,
            "passing_percentage": self.passing_percentage
        }


def calculate_statistics(data: List[float]) -> DescriptiveStatistics:
    """
    Calculate comprehensive descriptive statistics.

    Args:
        data: List of numerical values

    Returns:
        DescriptiveStatistics: Complete statistical summary

    Example:
        >>> scores = [75, 80, 85, 90, 65, 70, 88]
        >>> stats = calculate_statistics(scores)
        >>> print(f"Mean: {stats.mean:.2f}, Std: {stats.std:.2f}")
    """
    if not data:
        return DescriptiveStatistics(
            count=0, mean=0.0, std=0.0, variance=0.0,
            min=0.0, max=0.0, range=0.0, median=0.0,
            mode=None, q1=0.0, q2=0.0, q3=0.0, iqr=0.0,
            skewness=0.0, kurtosis=0.0, cv=0.0
        )

    arr = np.array(data)
    count = len(arr)

    # Basic statistics
    mean = float(np.mean(arr))
    std = float(np.std(arr, ddof=1)) if count > 1 else 0.0
    variance = float(np.var(arr, ddof=1)) if count > 1 else 0.0
    min_val = float(np.min(arr))
    max_val = float(np.max(arr))
    range_val = max_val - min_val
    median = float(np.median(arr))

    # Mode calculation
    try:
        mode_result = scipy_stats.mode(arr, keepdims=True)
        mode = float(mode_result.mode[0]) if mode_result.count[0] > 1 else None
    except (ValueError, IndexError):
        mode = None

    # Quartiles
    q1 = float(np.percentile(arr, 25))
    q2 = float(np.percentile(arr, 50))
    q3 = float(np.percentile(arr, 75))
    iqr = q3 - q1

    # Higher moments
    skewness = float(scipy_stats.skew(arr)) if count > 2 else 0.0
    kurtosis = float(scipy_stats.kurtosis(arr)) if count > 3 else 0.0

    # Coefficient of variation
    cv = (std / mean * 100) if mean != 0 else 0.0

    return DescriptiveStatistics(
        count=count,
        mean=mean,
        std=std,
        variance=variance,
        min=min_val,
        max=max_val,
        range=range_val,
        median=median,
        mode=mode,
        q1=q1,
        q2=q2,
        q3=q3,
        iqr=iqr,
        skewness=skewness,
        kurtosis=kurtosis,
        cv=cv
    )


def calculate_percentile(data: List[float], percentile: float) -> float:
    """
    Calculate a specific percentile of the data.

    Args:
        data: List of numerical values
        percentile: Percentile to calculate (0-100)

    Returns:
        float: Value at the specified percentile

    Example:
        >>> scores = [60, 70, 75, 80, 85, 90, 95]
        >>> p90 = calculate_percentile(scores, 90)
        >>> print(f"90th percentile: {p90}")
    """
    if not data:
        return 0.0
    return float(np.percentile(data, percentile))


def calculate_distribution(
    data: List[float],
    bins: int = 10,
    normalize: bool = False
) -> DistributionAnalysis:
    """
    Analyze the distribution of data.

    Performs histogram analysis, normality testing, and
    distribution type detection.

    Args:
        data: List of numerical values
        bins: Number of bins for histogram
        normalize: Whether to normalize histogram counts

    Returns:
        DistributionAnalysis: Distribution analysis results

    Example:
        >>> scores = [65, 70, 72, 75, 78, 80, 82, 85, 88, 90]
        >>> dist = calculate_distribution(scores)
        >>> print(f"Normal: {dist.is_normal}, Type: {dist.distribution_type}")
    """
    if not data or len(data) < 3:
        return DistributionAnalysis(
            histogram=[],
            bin_edges=[],
            is_normal=False,
            normality_p_value=0.0,
            distribution_type="insufficient_data",
            percentiles={}
        )

    arr = np.array(data)

    # Create histogram
    hist, edges = np.histogram(arr, bins=bins)
    if normalize:
        hist = hist / len(data)

    # Normality test (Shapiro-Wilk for small samples, D'Agostino for larger)
    if len(data) < 50:
        try:
            _, p_value = scipy_stats.shapiro(arr)
        except ValueError:
            p_value = 0.0
    else:
        try:
            _, p_value = scipy_stats.normaltest(arr)
        except ValueError:
            p_value = 0.0

    is_normal = p_value > 0.05

    # Detect distribution type based on skewness and kurtosis
    skewness = scipy_stats.skew(arr)
    kurtosis = scipy_stats.kurtosis(arr)

    if is_normal:
        distribution_type = "normal"
    elif abs(skewness) < 0.5:
        distribution_type = "symmetric"
    elif skewness > 0.5:
        distribution_type = "right_skewed"
    elif skewness < -0.5:
        distribution_type = "left_skewed"
    else:
        distribution_type = "unknown"

    # Key percentiles
    percentiles = {
        5: float(np.percentile(arr, 5)),
        10: float(np.percentile(arr, 10)),
        25: float(np.percentile(arr, 25)),
        50: float(np.percentile(arr, 50)),
        75: float(np.percentile(arr, 75)),
        90: float(np.percentile(arr, 90)),
        95: float(np.percentile(arr, 95))
    }

    return DistributionAnalysis(
        histogram=[int(h) for h in hist],
        bin_edges=[float(e) for e in edges],
        is_normal=is_normal,
        normality_p_value=float(p_value),
        distribution_type=distribution_type,
        percentiles=percentiles
    )


def calculate_attainment_distribution(
    attainments: List[float],
    excellent_threshold: float = 0.8,
    good_threshold: float = 0.7,
    satisfactory_threshold: float = 0.6
) -> AttainmentDistribution:
    """
    Calculate distribution of attainment levels.

    Categorizes attainment values into standard levels:
    - Excellent: >= excellent_threshold
    - Good: >= good_threshold
    - Satisfactory: >= satisfactory_threshold
    - Needs Improvement: < satisfactory_threshold

    Args:
        attainments: List of attainment values (0-1 scale)
        excellent_threshold: Threshold for excellent
        good_threshold: Threshold for good
        satisfactory_threshold: Threshold for satisfactory

    Returns:
        AttainmentDistribution: Distribution counts and percentages

    Example:
        >>> attainments = [0.85, 0.72, 0.65, 0.58, 0.91, 0.77]
        >>> dist = calculate_attainment_distribution(attainments)
        >>> print(f"Passing: {dist.passing_percentage:.1f}%")
    """
    if not attainments:
        return AttainmentDistribution(
            excellent_count=0,
            good_count=0,
            satisfactory_count=0,
            needs_improvement_count=0,
            total_count=0
        )

    excellent = sum(1 for a in attainments if a >= excellent_threshold)
    good = sum(1 for a in attainments if good_threshold <= a < excellent_threshold)
    satisfactory = sum(1 for a in attainments if satisfactory_threshold <= a < good_threshold)
    needs_improvement = sum(1 for a in attainments if a < satisfactory_threshold)

    return AttainmentDistribution(
        excellent_count=excellent,
        good_count=good,
        satisfactory_count=satisfactory,
        needs_improvement_count=needs_improvement,
        total_count=len(attainments)
    )


def calculate_correlation(
    x: List[float],
    y: List[float]
) -> Tuple[float, float]:
    """
    Calculate Pearson correlation coefficient.

    Args:
        x: First variable values
        y: Second variable values

    Returns:
        Tuple[float, float]: Correlation coefficient and p-value

    Example:
        >>> clo1 = [0.75, 0.80, 0.65, 0.90, 0.85]
        >>> clo2 = [0.70, 0.78, 0.68, 0.88, 0.82]
        >>> r, p = calculate_correlation(clo1, clo2)
        >>> print(f"Correlation: {r:.3f}, p-value: {p:.4f}")
    """
    if len(x) != len(y) or len(x) < 3:
        return 0.0, 1.0

    r, p = scipy_stats.pearsonr(x, y)
    return float(r), float(p)


def detect_outliers(
    data: List[float],
    method: str = "iqr"
) -> Tuple[List[int], List[float]]:
    """
    Detect outliers in data.

    Supports multiple detection methods:
    - "iqr": Interquartile range method (1.5 * IQR)
    - "zscore": Z-score method (|z| > 3)
    - "modified_zscore": Modified z-score using MAD

    Args:
        data: List of numerical values
        method: Detection method to use

    Returns:
        Tuple[List[int], List[float]]: Indices and values of outliers

    Example:
        >>> scores = [75, 80, 85, 25, 90, 95, 88, 150]
        >>> indices, values = detect_outliers(scores)
        >>> print(f"Outliers at indices {indices}: {values}")
    """
    if not data or len(data) < 4:
        return [], []

    arr = np.array(data)
    outlier_indices = []
    outlier_values = []

    if method == "iqr":
        q1 = np.percentile(arr, 25)
        q3 = np.percentile(arr, 75)
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        for i, val in enumerate(data):
            if val < lower_bound or val > upper_bound:
                outlier_indices.append(i)
                outlier_values.append(val)

    elif method == "zscore":
        mean = np.mean(arr)
        std = np.std(arr)
        if std > 0:
            for i, val in enumerate(data):
                z = abs((val - mean) / std)
                if z > 3:
                    outlier_indices.append(i)
                    outlier_values.append(val)

    elif method == "modified_zscore":
        median = np.median(arr)
        mad = np.median(np.abs(arr - median))
        if mad > 0:
            for i, val in enumerate(data):
                modified_z = 0.6745 * (val - median) / mad
                if abs(modified_z) > 3.5:
                    outlier_indices.append(i)
                    outlier_values.append(val)

    return outlier_indices, outlier_values


def calculate_effect_size(
    group1: List[float],
    group2: List[float]
) -> float:
    """
    Calculate Cohen's d effect size between two groups.

    Useful for comparing attainment between cohorts or
    before/after an intervention.

    Args:
        group1: First group values
        group2: Second group values

    Returns:
        float: Cohen's d effect size

    Interpretation:
        - |d| < 0.2: Negligible
        - 0.2 <= |d| < 0.5: Small
        - 0.5 <= |d| < 0.8: Medium
        - |d| >= 0.8: Large

    Example:
        >>> cohort_2023 = [0.65, 0.70, 0.68, 0.72, 0.69]
        >>> cohort_2024 = [0.75, 0.78, 0.80, 0.76, 0.82]
        >>> d = calculate_effect_size(cohort_2023, cohort_2024)
        >>> print(f"Effect size: {d:.3f}")
    """
    if not group1 or not group2:
        return 0.0

    n1, n2 = len(group1), len(group2)
    mean1, mean2 = np.mean(group1), np.mean(group2)
    var1, var2 = np.var(group1, ddof=1), np.var(group2, ddof=1)

    # Pooled standard deviation
    pooled_std = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))

    if pooled_std == 0:
        return 0.0

    return float((mean2 - mean1) / pooled_std)


def perform_trend_analysis(
    time_series: List[Tuple[str, float]]
) -> Dict:
    """
    Analyze trend in time-series attainment data.

    Detects whether attainment is improving, declining,
    or stable over time.

    Args:
        time_series: List of (period_label, attainment_value) tuples

    Returns:
        Dict: Trend analysis results including direction and strength

    Example:
        >>> data = [
        ...     ("Fall 2021", 0.65),
        ...     ("Spring 2022", 0.68),
        ...     ("Fall 2022", 0.72),
        ...     ("Spring 2023", 0.75)
        ... ]
        >>> trend = perform_trend_analysis(data)
        >>> print(f"Trend: {trend['direction']}, Slope: {trend['slope']:.4f}")
    """
    if len(time_series) < 2:
        return {
            "direction": "insufficient_data",
            "slope": 0.0,
            "r_squared": 0.0,
            "p_value": 1.0,
            "forecast_next": None
        }

    # Extract values and create time indices
    values = [v for _, v in time_series]
    x = np.arange(len(values))
    y = np.array(values)

    # Linear regression
    slope, intercept, r_value, p_value, std_err = scipy_stats.linregress(x, y)

    # Determine trend direction
    if p_value > 0.05:
        direction = "stable"
    elif slope > 0.01:
        direction = "improving"
    elif slope < -0.01:
        direction = "declining"
    else:
        direction = "stable"

    # Forecast next period
    forecast_next = float(slope * len(values) + intercept)

    return {
        "direction": direction,
        "slope": float(slope),
        "intercept": float(intercept),
        "r_squared": float(r_value ** 2),
        "p_value": float(p_value),
        "std_error": float(std_err),
        "forecast_next": forecast_next,
        "periods": [label for label, _ in time_series],
        "values": values
    }
