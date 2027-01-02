# myTimeSeries

`myTimeSeries` is a Python package for storing and reading financial time-series data in SQLite. It manages sector and
industry quotation counts and percentage changes, as well as analyst, derivative, fundamental, performance, and
overall score histories for securities.

## Features

- SQLite-backed tables and APIs for sectors, industries, and per-ISIN score histories.
- Sector and industry table views with aggregate quote totals and average percentage changes.
- Score history updates sourced from a compatible ranking database.
- Trend classification and fit metrics for all five score categories, persisted alongside the histories.
- Daily update-permission checks and a database safety copy when the main instance is closed.

## Requirements

- Python 3.14 or newer, as declared in `pyproject.toml`.
- Poetry for installing the project from this repository.
- The companion packages `mydatabase`, `myfilebase`, `mytuple`, `mysqlupdatemanager`, and `mysharesdefinition`.

The companion packages are imported by the runtime code but are not declared in this project's `pyproject.toml`.
Install and configure them separately before importing `mytimeseries`. The tests mock these packages, so they do not
need to be installed just to run the test suite.

## Installation

Clone or otherwise obtain this repository, then install the project with Poetry:

```bash
poetry install
```

This installs the project itself; it does not install the companion packages. Install `pytest` in the environment if
you want to run the test suite.

## Quick start

Pass a directory and SQLite filename to `MyTimeSeries`. The database and its tables are initialized during instance
creation. The table methods return rows with a `Total` row prepended. Always close the instance when finished;
`close_time_series()` closes the connections and creates a safety copy.

```python
from mytimeseries import MyTimeSeries

time_series = MyTimeSeries("./data", "time_series_data_base.db")
try:
    print(time_series.get_sector_table())
    print(time_series.get_industries_table())

    analyst_trends = time_series.get_analyst_score_trends()
    print(analyst_trends)
finally:
    time_series.close_time_series()
```

The main API also provides `get_derivate_score_trends()`, `get_fundamental_score_trends()`,
`get_performance_score_trends()`, and `get_overall_score_trends()`. Each returns a dictionary keyed by ISIN. Each value
contains:

- `classification`: `constant`, `steadily_increasing`, `steadily_decreasing`, `upward_step`, `downward_step`,
  `positive_peak`, `negative_peak`, or `insufficient_data`.
- `slope`: overall linear change in score units per observation (not necessarily per day).
- `r_squared`: goodness of fit for the selected trend model, bounded between 0 and 1.
- `change_point`: optional zero-based split or turning-point index in chronological order.
- `score`: combined score derived from the classification and fit metrics.

Histories are stored newest-first and reversed for chronological fitting. A `positive_peak` rises and then falls; a
`negative_peak` falls and then rises. The fitter compares constant, linear, step, and two-segment peak/trough models
using the Bayesian Information Criterion (BIC). Each ISIN's history needs at least five observations for the public
trend APIs to fit it; shorter histories are returned as `insufficient_data` with `None` metric values. Results are
persisted as JSON in the corresponding evaluation column of `scores_time_series` (for example, `analyst_score_eval`
or `overall_score_eval`).

Methods that update sectors, industries, or scores only write changes when the daily update-permission check allows
them. `update_scores()` also requires access to a compatible ranking database.

## Configuration

The main instance accepts the local database directory and filename directly. If omitted, the package uses the defaults
provided by its database companion package. The following environment variables override the source-defined paths for
safety copies and ranking data:

| Variable | Purpose |
| --- | --- |
| `SAFETY_COPY_DIR` | Writable directory for the safety copy created by `close_time_series()`. |
| `RANKING_DATA_BASE` | Path to the SQLite ranking database used to refresh scores. |

Both variables have developer-specific fallback paths in the source. Set them explicitly for your environment before
creating safety copies or refreshing scores.

## Project layout

```text
mytimeseries/
├── myTimeSeries.py                       # Main API and orchestration
├── mySectorsTimeSeries.py                # Sector data API
├── myIndustriesTimeSeries.py             # Industry data API
├── myScoresTimeSeries.py                 # Score data API
├── myTimeSeriesEvaluation.py             # Score trend fitting and scoring
├── myTableSQL*TimeSeries.py              # SQLite table operations
├── myTableSQLDifferentialRankingWatchList.py # Ranking-list integration
└── *Definitions.py                       # Table and column definitions
tests/                                    # pytest suite
```

## Tests

The test suite uses `pytest` and mocks the external companion packages. After installing `pytest`, run:

```bash
python -m pytest
```