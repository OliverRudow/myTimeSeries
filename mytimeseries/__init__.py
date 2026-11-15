"""myTimeSeries — time-series data for sectors, industries, and scores."""

__version__: str = "0.3.0"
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
from mytimeseries.myTableSQLUpdateManager import MyTableSQLUpdateManager

__all__: list[str] = [
    "MyTimeSeries",
    "MySectorsTimeSeries",
    "MyIndustriesTimeSeries",
    "MyScoresTimeSeries",
    "MyTableSQLSectorsTimeSeries",
    "MyTableSQLIndustriesTimeSeries",
    "MyTableSQLScoresTimeSeries",
    "MyTableSQLUpdateManager",
]
