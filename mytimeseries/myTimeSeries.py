"""Main entry point for the myTimeSeries package.

The :class:`MyTimeSeries` class orchestrates all time-series components
(sectors, industries, scores) and manages the shared SQLite database connection.
"""

import dataclasses
import logging
import os
from typing import Optional

from mydatabase import mySQLDataBase
from myfilebase import myFileBase
from mysqlupdatemanager import myTableSQLUpdateManager
from mytimeseries import myIndustriesTimeSeriesDefinitions, myIndustriesTimeSeries
from mytimeseries import mySectorsTimeSeries
from mytimeseries import myScoresTimeSeries

_logger: logging.Logger = logging.getLogger(__name__)

# Default working directory — override via environment variable.
STR_WORKING_DIRECTORY: str = os.environ.get(
    'MYWATCHLIST_DATA_DIR', os.path.join(os.path.expanduser('~'), 'PycharmProjects', 'Data'))

# Default safety-copy directory — override via environment variable.
STR_TARGET_DIRECTORY_FOR_SAFETY_COPY: str = os.environ.get(
    'SAFETY_COPY_DIR',
    '/Users/oliverrudow/Library/Mobile Documents/com~apple~CloudDocs/PycharmProjects/Data',
)


@dataclasses.dataclass(init=False)
class MyTimeSeries(mySQLDataBase.MySQLDataBase):
    """Orchestrates all time-series components and manages the shared SQLite database."""

    # Data Base Working Directory
    _str_working_directory: str = dataclasses.field(init=False, default_factory=str)

    # Data Base File Name
    _str_data_base_file_name: str = dataclasses.field(init=False, default_factory=str)

    # Safety Directory
    _str_target_directory_for_safety_copy: str = dataclasses.field(init=False, default_factory=str)

    # FileBase
    _my_file: myFileBase.MyFileBase = dataclasses.field(repr=False, default_factory=type(myFileBase.MyFileBase))

    # Industries Time Series
    _my_industries_time_series: myIndustriesTimeSeries.MyIndustriesTimeSeries = (
        dataclasses.field(repr=False, default_factory=type(myIndustriesTimeSeries.MyIndustriesTimeSeries))
    )

    # Sector Time Series
    _my_sectors_time_series: mySectorsTimeSeries.MySectorsTimeSeries = (
        dataclasses.field(repr=False, default_factory=type(mySectorsTimeSeries.MySectorsTimeSeries))
    )

    # Scores Time Series
    _my_scores_time_series: myScoresTimeSeries.MyScoresTimeSeries = (
        dataclasses.field(repr=False, default_factory=type(myScoresTimeSeries.MyScoresTimeSeries))
    )

    # Update Manager
    _my_table_sql_update_manager: myTableSQLUpdateManager.MyTableSQLUpdateManager = (
        dataclasses.field(repr=False, default_factory=type(myTableSQLUpdateManager.MyTableSQLUpdateManager))
    )

    _bool_update_permission: bool = dataclasses.field(init=False, default=False)


    def __init__(self, str_working_directory: Optional[str] = None,
                 str_data_base_filename: Optional[str] = None) -> None:
        super().__init__()

        self._str_target_directory_for_safety_copy = STR_TARGET_DIRECTORY_FOR_SAFETY_COPY

        # init FileBase w/o Config
        self._my_file = myFileBase.MyFileBase()

        # init working directory for Data Base
        if str_working_directory is not None:

            self._my_file.set_directory(str_working_directory)

            self._str_working_directory = str_working_directory

        else:

            self._my_file.set_directory(myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_DIR_NAME)

            self._str_working_directory = myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_DIR_NAME

        # init data base filename
        if str_data_base_filename is not None:

            self._my_file.set_file_name(str_data_base_filename)

            self._str_data_base_file_name = str_data_base_filename

        else:

            self._my_file.set_file_name(myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_FILE_NAME)

            self._str_data_base_file_name = myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_FILE_NAME

        self._my_file.set_target_directory_for_copy(self._str_target_directory_for_safety_copy)

        # SQL Data Base Name
        self.set_sql_data_base_name(self._my_file.get_entire_file_name)

        # SQL Data Base Connection Settings
        self.set_sql_connection_timeout(myIndustriesTimeSeriesDefinitions.DATA_BASE_TIMEOUT)
        self.set_sql_connection_uri(myIndustriesTimeSeriesDefinitions.DATA_BASE_CONNECTION_URI)

        # Open SQL DataBase
        self.open_sql_data_base()

        self._my_industries_time_series = myIndustriesTimeSeries.MyIndustriesTimeSeries(
            self._str_working_directory, self._str_data_base_file_name
        )
        self._my_sectors_time_series = mySectorsTimeSeries.MySectorsTimeSeries(
            self._str_working_directory, self._str_data_base_file_name
        )
        self._my_scores_time_series = myScoresTimeSeries.MyScoresTimeSeries(
            self._str_working_directory, self._str_data_base_file_name
        )

        self._my_table_sql_update_manager = myTableSQLUpdateManager.MyTableSQLUpdateManager(
            self._my_sql_connection, self._my_sql_cursor
        )

        self._bool_update_permission = self._my_table_sql_update_manager.check_update_time_series_permission()

    # Sector methods
    def update_sectors(self, list_sectors: list) -> None:
        """Update sector data if the daily update permission is granted."""
        if self._bool_update_permission:
            self._my_sectors_time_series.set_list_sector_tuples(list_sectors)
            self._my_sectors_time_series.update_sectors()

    def update_sectors_change_percent(self, list_change_percent: list[tuple]) -> None:
        """Update sector change-percentage data if the daily update permission is granted."""
        if self._bool_update_permission:
            self._my_sectors_time_series.set_list_sector_percent_changes_tuples(list_change_percent)
            self._my_sectors_time_series.update_change_percent()

    def get_sector_table(self) -> list[tuple]:
        """Return the sector table with a 'Total' row prepended."""
        _int_number_quotes: int = self._my_sectors_time_series.get_sum_quotes_all_sectors()
        _float_average_change_percent: float = self._my_sectors_time_series.get_average_change_percent_all_sectors()
        _tuple: tuple = ('Total', _int_number_quotes, _float_average_change_percent, '')

        _list_table: list = self._my_sectors_time_series.get_table_data()
        _list_table.insert(0, _tuple)
        return _list_table

    # Industry methods
    def update_industries(self, list_industries: list) -> None:
        """Update industry data if the daily update permission is granted."""
        if self._bool_update_permission:
            self._my_industries_time_series.set_list_industries_tuples(list_industries)
            self._my_industries_time_series.update_industries()

    def update_industries_change_percent(self, list_industries_change_percent: list[tuple]) -> None:
        """Update industry change-percentage data if the daily update permission is granted."""
        if self._bool_update_permission:
            self._my_industries_time_series.set_list_industries_percent_changes_tuples(
                list_industries_change_percent
            )
            self._my_industries_time_series.update_change_percent()

    def get_industries_table(self) -> list[tuple]:
        """Return the industries table with a 'Total' row prepended."""
        _int_number_quotes: int = self._my_industries_time_series.get_sum_quotes_all_industries()
        _float_average_change_percent: float = self._my_industries_time_series.get_average_change_percent_all_industries()
        _tuple: tuple = ('Total', _int_number_quotes, _float_average_change_percent, '')

        _list_table: list = self._my_industries_time_series.get_table_data()
        _list_table.insert(0, _tuple)
        return _list_table

    # Score methods
    def update_scores(self) -> None:
        """Refresh all scores and trend evaluations when daily updates are permitted."""
        if self._bool_update_permission:
            self._my_scores_time_series.update_all_score_values()
            # Persist the trend fit for every score category after refreshing histories.
            self.get_analyst_score_trends()
            self.get_derivate_score_trends()
            self.get_fundamental_score_trends()
            self.get_performance_score_trends()
            self.get_overall_score_trends()

    def get_analyst_score_trends(self) -> dict[str, dict]:
        """Return the fitted analyst-score trend for each stored ISIN.

        Each ISIN maps to a result containing ``classification`` (the selected
        trend shape), ``slope`` (the overall linear change in score per
        observation), ``r_squared`` (the selected fit's explained variation),
        and ``change_point`` (an optional zero-based chronological split or
        turning-point index). Histories shorter than the configured minimum
        are marked as insufficient. See
        :func:`mytimeseries.myTimeSeriesEvaluation.fit_score_series` for
        the classification names and precise metric definitions.

        Each ISIN's result is stored as JSON in the ``analyst_score_eval``
        column of the ``scores_time_series`` table.
        """
        return self._my_scores_time_series.get_analyst_score_trends()

    def get_derivate_score_trends(self) -> dict[str, dict]:
        """Return fitted derivative-score trends and store them in ``derivate_score_eval``."""
        return self._my_scores_time_series.get_derivate_score_trends()

    def get_fundamental_score_trends(self) -> dict[str, dict]:
        """Return fitted fundamental-score trends and store them in ``fundamentals_score_eval``."""
        return self._my_scores_time_series.get_fundamental_score_trends()

    def get_performance_score_trends(self) -> dict[str, dict]:
        """Return fitted performance-score trends and store them in ``performance_score_eval``."""
        return self._my_scores_time_series.get_performance_score_trends()

    def get_overall_score_trends(self) -> dict[str, dict]:
        """Return fitted overall-score trends and store them in ``overall_score_eval``."""
        return self._my_scores_time_series.get_overall_score_trends()

    def get_industrie_score_trends(self, str_industrie: str) -> dict[str, dict]:
        """Return fitted industrie-score trends and store them in ``industrie_score_eval``."""
        return self._my_industries_time_series.get_industries_time_series_trends(str_industrie)

    def get_score_lists_per_isin(self, str_isin: str) -> dict[str, list]:
        """Return one ISIN's score histories keyed by score column, newest first."""
        return self._my_scores_time_series.get_score_lists_per_isin(str_isin)

    def get_score_value_one_five_twenty_delta_one_per_isin(self, str_isin: str) -> dict[str, dict]:
        """Return all stored score histories for one ISIN, newest observation first."""
        return self._my_scores_time_series.get_score_value_one_five_twenty_delta_one_per_isin(str_isin)

    # Shared maintenance methods
    def update_date(self) -> None:
        """Record today's date as the last update date."""
        self._my_table_sql_update_manager.set_update_date()

    def close_time_series(self) -> None:
        """Close all database connections and create a safety copy."""
        self._my_industries_time_series.close_industries_time_series()
        self._my_sectors_time_series.close_sectors_time_series()
        self._my_scores_time_series.close_scores_time_series()
        self._my_table_sql_update_manager.close_sql_data_base()
        self._my_file.make_copy_from_file()
        self._my_file.close()


if __name__ == "__main__":
    myTimeSeries =  MyTimeSeries(STR_WORKING_DIRECTORY, 'time_series_data_base.db')

    # print(myTimeSeries.get_industrie_score_trends('Software - Infrastructure'))

    myTimeSeries.get_analyst_score_trends()
    myTimeSeries.get_derivate_score_trends()
    myTimeSeries.get_fundamental_score_trends()
    myTimeSeries.get_performance_score_trends()
    myTimeSeries.get_overall_score_trends()
    print(myTimeSeries.get_score_lists_per_isin('AN8068571086'))
    print(myTimeSeries.get_score_value_one_five_twenty_delta_one_per_isin('AN8068571086'))
    myTimeSeries.close_time_series()