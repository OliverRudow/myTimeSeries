"""Model fitting and classification for analyst-score time series."""

import math
from typing import Optional


def _solve_three_by_three(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Solve a 3x3 linear system using Gaussian elimination with pivoting.

    The peak-fit model builds a system of normal equations to estimate the
    value at its turning point and the slopes on either side. Partial pivoting
    swaps in the row with the largest available coefficient to reduce numeric
    instability. A singular system raises ``ValueError`` so the caller can
    skip that candidate model.
    """
    augmented = [row[:] + [value] for row, value in zip(matrix, vector)]

    for column in range(3):
        pivot = max(range(column, 3), key=lambda row: abs(augmented[row][column]))
        if abs(augmented[pivot][column]) < 1e-12:
            raise ValueError('The fit matrix is singular.')
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]

        divisor = augmented[column][column]
        augmented[column] = [value / divisor for value in augmented[column]]

        for row in range(3):
            if row == column:
                continue
            factor = augmented[row][column]
            augmented[row] = [
                value - factor * pivot_value
                for value, pivot_value in zip(augmented[row], augmented[column])
            ]

    return [augmented[row][3] for row in range(3)]


def fit_score_series(list_scores: list) -> dict:
    """Fit candidate trend shapes to one stored analyst-score history.

    The stored scores are newest-first; this function reverses them so index
    zero is the oldest observation and indices increase chronologically. It
    compares a constant model, a single straight line, a two-level step, and
    continuous two-segment models with a peak or trough. The Bayesian
    Information Criterion (BIC) selects the best-fitting model while penalizing
    models with more parameters. A constant model is also compared directly
    with the selected candidate.

    The returned dictionary always has the following fields:

    ``classification``
        Name of the selected shape: ``constant``, ``steadily_increasing``,
        ``steadily_decreasing``, ``upward_step``, ``downward_step``,
        ``positive_peak`` (rises, then falls), or ``negative_peak`` (falls,
        then rises). Invalid, non-finite, non-numeric, or too-short input is
        marked ``insufficient_data``.
    ``slope``
        Ordinary least-squares slope across the entire chronological series,
        in score units per observation. This is an overall linear summary,
        even when another model (such as a step or peak) is selected; it is
        not a per-day rate unless observations are equally spaced by day.
    ``r_squared``
        Coefficient of determination for the selected fit, calculated as
        ``1 - (fit residual sum of squares / total sum of squares)`` and
        bounded to the interval from zero to one. A perfect fit has value one.
    ``change_point``
        Optional zero-based index in chronological order. For a step model it
        identifies the first observation in the new level; for a peak model
        it identifies the turning-point observation. It is ``None`` for a
        constant or linear model, and when there is insufficient data.

    This lower-level fitting function requires at least two valid observations.
    The public per-ISIN API applies the separately configured minimum history
    length before calling it.
    """
    result = {
        'classification': 'insufficient_data',
        'slope': None,
        'r_squared': None,
        'change_point': None,
    }

    if not isinstance(list_scores, (list, tuple)) or len(list_scores) < 2:
        return result
    if any(
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        for value in list_scores
    ):
        return result

    values = [float(value) for value in reversed(list_scores)]
    number_values = len(values)
    average = sum(values) / number_values
    total_squares = sum((value - average) ** 2 for value in values)
    x_average = (number_values - 1) / 2
    x_squares = sum((index - x_average) ** 2 for index in range(number_values))
    overall_slope = sum(
        (index - x_average) * (value - average)
        for index, value in enumerate(values)
    ) / x_squares

    if total_squares == 0:
        result.update(classification='constant', slope=0.0, r_squared=1.0)
        return result

    def calculate_bic(sum_squared_errors: float, parameters: int) -> float:
        """Return BIC for a candidate, using a small floor to avoid log(0).

        Lower values are preferred. ``parameters`` counts the fitted model
        parameters, so BIC trades residual error against model complexity.
        """
        mean_square_floor = max(1e-12, (max(abs(value) for value in values) ** 2) * 1e-12)
        mean_square_error = max(sum_squared_errors / number_values, mean_square_floor)
        return number_values * math.log(mean_square_error) + parameters * math.log(number_values)

    def calculate_r_squared(sum_squared_errors: float) -> float:
        """Convert a candidate's residual error to a bounded R-squared value."""
        return max(0.0, min(1.0, 1 - sum_squared_errors / total_squares))

    candidates: list[tuple[float, str, float, Optional[int]]] = []

    line_intercept = average - overall_slope * x_average
    line_errors = sum(
        (value - (line_intercept + overall_slope * index)) ** 2
        for index, value in enumerate(values)
    )
    line_classification = 'steadily_increasing' if overall_slope > 0 else 'steadily_decreasing'
    candidates.append((calculate_bic(line_errors, 2), line_classification, line_errors, None))

    for split in range(1, number_values):
        before = values[:split]
        after = values[split:]
        before_average = sum(before) / len(before)
        after_average = sum(after) / len(after)
        step_errors = sum((value - before_average) ** 2 for value in before)
        step_errors += sum((value - after_average) ** 2 for value in after)
        if after_average != before_average:
            step_classification = (
                'upward_step' if after_average > before_average else 'downward_step'
            )
            candidates.append((
                calculate_bic(step_errors, 3), step_classification, step_errors, split
            ))

    for pivot in range(1, number_values - 1):
        design_rows: list[list[float]] = []
        for index in range(number_values):
            if index <= pivot:
                design_rows.append([1.0, float(index - pivot), 0.0])
            else:
                design_rows.append([1.0, 0.0, float(index - pivot)])

        matrix = [
            [sum(row[left] * row[right] for row in design_rows) for right in range(3)]
            for left in range(3)
        ]
        vector = [
            sum(row[column] * value for row, value in zip(design_rows, values))
            for column in range(3)
        ]
        try:
            pivot_value, slope_before, slope_after = _solve_three_by_three(matrix, vector)
        except ValueError:
            continue

        fitted_values = [
            pivot_value + slope_before * (index - pivot)
            if index <= pivot else pivot_value + slope_after * (index - pivot)
            for index in range(number_values)
        ]
        peak_errors = sum(
            (value - fitted_value) ** 2 for value, fitted_value in zip(values, fitted_values)
        )
        if slope_before > 0 and slope_after < 0:
            peak_classification = 'positive_peak'
        elif slope_before < 0 and slope_after > 0:
            peak_classification = 'negative_peak'
        else:
            continue
        candidates.append((
            calculate_bic(peak_errors, 3), peak_classification, peak_errors, pivot
        ))

    best_bic, classification, fit_errors, change_point = min(candidates, key=lambda item: item[0])
    constant_bic = calculate_bic(total_squares, 1)
    if constant_bic <= best_bic:
        classification = 'constant'
        fit_errors = total_squares
        change_point = None

    result.update(
        classification=classification,
        slope=overall_slope,
        r_squared=calculate_r_squared(fit_errors),
        change_point=change_point,
    )
    return result


fit_analyst_score_series = fit_score_series