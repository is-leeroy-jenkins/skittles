"""Check normality and variance assumptions for independent groups.

Purpose:
    Provides the assumption checks used in the statistical-analysis skill. Results support
    test selection and do not replace plots, study design review, or substantive judgment.
"""

from math import isfinite
from numbers import Real
from typing import Any, Dict, List

from scipy.stats import levene, shapiro


def throw_if(name: str, value: object) -> None:
    """Reject a required argument that is missing or blank.

    Purpose:
        Centralizes the required-value guard used by this module.

    Args:
        name (str): Argument name included in the error.
        value (object): Argument value to check.

    Returns:
        None: Raises when the required value is unusable.

    Raises:
        ValueError: The value is None, blank, or an empty collection.
    """
    if value is None or isinstance(value, str) and not value.strip():
        raise ValueError(f'Argument "{name}" cannot be empty.')
    if isinstance(value, (list, tuple, dict, set)) and not value:
        raise ValueError(f'Argument "{name}" cannot be empty.')


def check_assumptions(groups: List[List[float]], alpha: float = 0.05) -> Dict[str, Any]:
    """Check Shapiro-Wilk normality and Levene equal-variance assumptions.

    Purpose:
        Applies Shapiro-Wilk to groups with 3 through 5000 observations and median-centered
        Levene testing to at least two groups. The result records each test and its limits.

    Args:
        groups (List[List[float]]): At least two nonempty independent groups of finite numbers.
        alpha (float): Significance threshold strictly between 0 and 1. Defaults to 0.05.

    Returns:
        Dict[str, Any]: Alpha, per-group normality results, and variance-homogeneity result.

    Raises:
        RuntimeError: Validation or statistical computation fails.
    """
    try:
        throw_if("groups", groups)
        if not isinstance(groups, list) or len(groups) < 2:
            raise TypeError("groups must be a list containing at least two groups.")
        if isinstance(alpha, bool) or not isinstance(alpha, Real) or not 0 < alpha < 1:
            raise ValueError("alpha must be a number strictly between 0 and 1.")

        numeric_groups = []
        for index, group in enumerate(groups):
            throw_if(f"groups[{index}]", group)
            if not isinstance(group, list):
                raise TypeError(f"groups[{index}] must be a list of numbers.")
            if any(isinstance(value, bool) or not isinstance(value, Real) for value in group):
                raise TypeError(f"groups[{index}] must contain only numeric values.")
            values = [float(value) for value in group]
            if any(not isfinite(value) for value in values):
                raise ValueError(f"groups[{index}] cannot contain NaN or infinite values.")
            numeric_groups.append(values)

        normality = []
        for index, values in enumerate(numeric_groups):
            if not 3 <= len(values) <= 5000:
                normality.append({"group": index, "available": False, "sample_size": len(values)})
                continue
            result = shapiro(values)
            normality.append(
                {
                    "group": index,
                    "available": True,
                    "sample_size": len(values),
                    "statistic": float(result.statistic),
                    "p_value": float(result.pvalue),
                    "normality_not_rejected": bool(result.pvalue >= alpha),
                }
            )

        if any(len(values) < 2 for values in numeric_groups):
            variance = {"available": False, "reason": "Each group needs at least two observations."}
        else:
            result = levene(*numeric_groups, center="median")
            variance = {
                "available": True,
                "statistic": float(result.statistic),
                "p_value": float(result.pvalue),
                "equal_variance_not_rejected": bool(result.pvalue >= alpha),
            }
        return {"alpha": float(alpha), "normality": normality, "variance_homogeneity": variance}
    except Exception as error:
        raise RuntimeError("Unable to check group assumptions.") from error
