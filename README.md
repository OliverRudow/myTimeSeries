# myTimeSeries

`myTimeSeries` is a Python package for storing and accessing time-series data in SQLite. It organizes data for
sectors and industries, including quotation counts and percentage changes, and maintains analyst, derivative,
fundamental, performance, and overall scores.

## Features

- Separate SQLite tables and APIs for sectors, industries, and scores.
- Table accessors for sector and industry data, including aggregate totals.
- Score updates sourced from a ranking database.
- Trend fits for every ISIN's analyst, derivative, fundamental, performance, and overall score histories.
- Daily update-permission checks and safety copies of the database.

## Requirements

- Python 3.14 or newer in the Python 3.x series, as specified by `pyproject.toml`.
- Poetry to install the project from this repository.
- The companion packages `mydatabase`, `myfilebase`, `mytuple`, `mysqlupdatemanager`, and `mysharesdefinition`.

The companion packages are imported by the runtime code but are not declared in this project's `pyproject.toml`.
Make them available in your environment separately before importing `mytimeseries`.

## Installation

Clone or otherwise obtain this repository, then install the project with Poetry:

```bash
poetry install
```

This installs the project itself; it does not install the companion packages listed above.

## Quick start

Create a `MyTimeSeries` instance with a database directory and filename. The database and its tables are initialized
when the instance is created. Close it when finished; closing also creates a safety copy.

```python
from mytimeseries import MyTimeSeries

time_series = MyTimeSeries("./data", "time_series_data_base.db")
try:
    sectors = time_series.get_sector_table()
    industries = time_series.get_industries_table()
    print(sectors)
    print(industries)
finally:
    time_series.close_time_series()
```

Analyze all stored score histories with the corresponding method:

```python
trends = time_series.get_analyst_score_trends()
derivate_trends = time_series.get_derivate_score_trends()
fundamental_trends = time_series.get_fundamental_score_trends()
performance_trends = time_series.get_performance_score_trends()
overall_trends = time_series.get_overall_score_trends()
```

Each method returns a dictionary keyed by ISIN. All fits are stored as JSON in
the corresponding `analyst_score_eval`, `derivate_score_eval`,
`fundamentals_score_eval`, `performance_score_eval`, or `overall_score_eval`
column of `scores_time_series`.
Each value contains a `classification`
(`constant`, `steadily_increasing`, `steadily_decreasing`, `upward_step`,
`downward_step`, `positive_peak`, `negative_peak`, or `insufficient_data`),
the fitted overall `slope` per observation, the selected fit's `r_squared`, and
an optional zero-based `change_point` in chronological order. A positive peak
rises and then falls; a negative peak falls and then rises. Stored arrays are
newest-first, and the fit reverses them before comparing constant, linear,
step, and two-segment peak models using BIC. The configurable
`INT_MIN_LENGTH_SCORE_DATA_SET` setting defaults to `5`; histories shorter
than this minimum are reported as `insufficient_data` without fitting.

The directory and filename are optional. If omitted, the package uses defaults provided by its database companion
package. Updates such as `update_sectors`, `update_industries`, and `update_scores` are only applied when the daily
update permission check allows them. Score updates also require a compatible ranking database.

## Configuration

Set these environment variables before starting Python to override the source-defined default paths:

| Variable | Purpose |
| --- | --- |
| `SAFETY_COPY_DIR` | Writable directory where database safety copies are stored. |
| `RANKING_DATA_BASE` | Path to the SQLite ranking database used to update scores. |

The code currently defines developer-specific default paths for both variables. Set them explicitly for your
environment, especially before running database updates or creating safety copies.

## Project layout

```text
mytimeseries/
├── myTimeSeries.py                       # Main API and orchestration
├── mySectorsTimeSeries.py                # Sector data API
├── myIndustriesTimeSeries.py             # Industry data API
├── myScoresTimeSeries.py                 # Score data API
├── myTimeSeriesEvaluation.py             # Analyst-score trend fitting
├── myTableSQL*TimeSeries.py              # SQLite table operations
├── myTableSQLUpdateManager.py            # Daily update permissions
└── *Definitions.py                       # Table and column definitions
tests/                                    # Test suite
```

## Tests

The test suite uses `pytest`. Install it in your development environment, then run:

```bash
python -m pytest
```