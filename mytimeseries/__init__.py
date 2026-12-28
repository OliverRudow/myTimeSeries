"""myTimeSeries — time-series data for sectors, industries, and scores."""

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import tomllib


def _get_version() -> str:
    """Return the version from project or installed distribution metadata."""
    project_file = Path(__file__).resolve().parent.parent / "pyproject.toml"
    if project_file.is_file():
        with project_file.open("rb") as file_project:
            return tomllib.load(file_project)["tool"]["poetry"]["version"]

    try:
        return version("mytimeseries")
    except PackageNotFoundError:
        return "0+unknown"


__version__: str = _get_version()
__author__: str = "Oliver Rudow"
__email__: str = "oliver.rudow@googlemail.com"
__copyright__: str = "Copyright 2026, Brain Center Höfen"

from mytimeseries.myTimeSeries import MyTimeSeries
from mytimeseries.mySectorsTimeSeries import MySectorsTimeSeries
from mytimeseries.myIndustriesTimeSeries import MyIndustriesTimeSeries
from mytimeseries.myScoresTimeSeries import MyScoresTimeSeries
from mytimeseries.myTableSQLSectorsTimeSeries import MyTableSQLSectorsTimeSeries
from mytimeseries.myTableSQLIndustriesTimeSeries import MyTableSQLIndustriesTimeSeries
from mytimeseries.myTableSQLScoresTimeSeries import MyTableSQLScoresTimeSeries
from mytimeseries.myTimeSeriesEvaluation import fit_score_series

__all__: list[str] = [
    "__version__",
    "MyTimeSeries",
    "MySectorsTimeSeries",
    "MyIndustriesTimeSeries",
    "MyScoresTimeSeries",
    "MyTableSQLSectorsTimeSeries",
    "MyTableSQLIndustriesTimeSeries",
    "MyTableSQLScoresTimeSeries",
    "fit_score_series",
]
