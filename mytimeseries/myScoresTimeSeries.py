"""High-level API for the scores time-series component."""

import dataclasses
import json
import logging
import os
from typing import Optional

from mytuple import myTuple
from mydatabase import mySQLDataBase
from myfilebase import myFileBase
from mytimeseries import myScoresTimeSeriesDefinitions
from mytimeseries import myTableSQLScoresTimeSeries, myTableSQLDifferentialRankingWatchList
from mytimeseries.myTimeSeriesEvaluation import (
    fit_score_series
)
from mysharesdefinition import myRankingWatchListDefinitions

_logger: logging.Logger = logging.getLogger(__name__)

# Default path to the ranking database — override via constructor or environment variable.
STR_RANKING_DATA_BASE_NAME: str = os.environ.get(
    'RANKING_DATA_BASE',
    '/Users/oliverrudow/PycharmProjects/Data/shares_data_base.db',
)


def check_numeric_list(my_list: list) -> bool:
    """Return True if *my_list* is non-empty and every element is int or float."""
    return bool(my_list) and all(isinstance(x, (int, float)) for x in my_list)

def get_score_value_one_five_twenty_delta_one(_list_scores: list) -> dict:
    """Extract score values at indices 1, 5, 20 and the 1-step delta from a score array.

    Returns a dict with keys ``1``, ``5``, ``20`` (score values) and ``'d1'``
    (percentage change between the first two elements).
    """
    result: dict = {}

    if not check_numeric_list(_list_scores):
        return result

    if len(_list_scores) >= 1:
        result[1] = _list_scores[0]
    else:
        result[1] = None

    if len(_list_scores) >= 5:
        result[5] = _list_scores[4]
    else:
        result[5] = None

    if len(_list_scores) >= 20:
        result[20] = _list_scores[19]
    else:
        result[20] = None

    if len(_list_scores) >= 2:
        if _list_scores[1] != 0:
            result['d1'] = round((_list_scores[0] - _list_scores[1]) / abs(_list_scores[1]) * 100, 2)
        else:
            result['d1'] = 0

    return result


# Database-backed score histories
@dataclasses.dataclass(init=False)
class MyScoresTimeSeries(mySQLDataBase.MySQLDataBase):
    """Orchestrates score time-series data: file handling, SQL access, and score updates."""

    # FileBase
    _my_file: myFileBase.MyFileBase = dataclasses.field(repr=False, default_factory=type(myFileBase.MyFileBase))

    # SQL Table Static Watch List
    _my_table_sql_scores_time_series: myTableSQLScoresTimeSeries.MyTableSQLScoresTimeSeries = (
        dataclasses.field(repr=False, default_factory=type(myTableSQLScoresTimeSeries.MyTableSQLScoresTimeSeries))
    )

    # Column indices
    _int_scores_time_series_quote_isin_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_analyst_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_derivate_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_fundamentals_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_performance_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_overall_score_column_index: int = dataclasses.field(repr=False, default=0)

    # Column names
    _str_scores_time_series_quote_isin_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_analyst_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_derivate_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_fundamentals_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_performance_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_overall_score_column_name: str = dataclasses.field(repr=False, default='')

    _list_column_names: list = dataclasses.field(repr=False, default_factory=list)

    _int_num_columns: int = dataclasses.field(repr=False, default=0)

    # Ranking watch list
    _str_ranking_data_base_file_name: str = dataclasses.field(repr=False, default='')

    _ranking_table_name: str = dataclasses.field(repr=False, default='')

    #
    _my_table_sql_differential_ranking_watch_list: myTableSQLDifferentialRankingWatchList.MyTableSQLDifferentialRankingWatchList = (
        dataclasses.field(repr=False, default_factory=type(myTableSQLDifferentialRankingWatchList.MyTableSQLDifferentialRankingWatchList))
    )

    # Database initialization and schema mapping
    def __init__(self, str_working_directory: Optional[str] = None,
                 str_data_base_filename: Optional[str] = None) -> None:
        super().__init__()

        # init myTuple
        self._index_tuple = myTuple.MyTuple

        # init FileBase w/o Config
        self._my_file = myFileBase.MyFileBase()

        # init working directory for Data Base
        if str_working_directory is not None:

            self._my_file.set_directory(str_working_directory)

        else:

            self._my_file.set_directory(myScoresTimeSeriesDefinitions.STR_DATA_BASE_DIR_NAME)

        # init data base filename
        if str_data_base_filename is not None:

            self._my_file.set_file_name(str_data_base_filename)

        else:

            self._my_file.set_file_name(myScoresTimeSeriesDefinitions.STR_DATA_BASE_FILE_NAME)

        self._list_column_names = []

        # SQL Data Base Name
        self.set_sql_data_base_name(self._my_file.get_entire_file_name)

        # SQL Data Base Connection Settings
        self.set_sql_connection_timeout(myScoresTimeSeriesDefinitions.DATA_BASE_TIMEOUT)

        self.set_sql_connection_uri(myScoresTimeSeriesDefinitions.DATA_BASE_CONNECTION_URI)

        # Open SQL DataBase
        self.open_sql_data_base()

        self._my_table_sql_scores_time_series = myTableSQLScoresTimeSeries.MyTableSQLScoresTimeSeries(
            self._my_sql_connection,
            self._my_sql_cursor)

        self._list_column_names =  self._my_table_sql_scores_time_series.get_column_names()

        if self._list_column_names.__len__() == 0:

            self._list_column_names = myScoresTimeSeriesDefinitions.LIST_SCORES_TIME_SERIES_COLUMN_NAMES

        self._int_num_columns = self._list_column_names.__len__()

        self._init_watch_list_column_indices()

        self._init_watch_list_column_names()

        self._str_ranking_data_base_file_name = STR_RANKING_DATA_BASE_NAME

        self._ranking_table_name = myRankingWatchListDefinitions.STR_DATA_BASE_TABLE_NAME

        self. _my_table_sql_differential_ranking_watch_list = myTableSQLDifferentialRankingWatchList.MyTableSQLDifferentialRankingWatchList(
            self._my_sql_connection,
            self._my_sql_cursor)

    def _init_watch_list_column_indices(self) -> None:
        """Resolve score table column positions from their definitions."""
        self._int_scores_time_series_quote_isin_column_index = self._list_column_names.index(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN[
                self._index_tuple.OPTION_NAME])

        self._int_scores_time_series_analyst_score_column_index = self._list_column_names.index(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE[
                self._index_tuple.OPTION_NAME])

        self._int_scores_time_series_derivate_score_column_index = self._list_column_names.index(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE[
                self._index_tuple.OPTION_NAME])

        self._int_scores_time_series_fundamentals_score_column_index = self._list_column_names.index(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE[
                self._index_tuple.OPTION_NAME])

        self._int_scores_time_series_performance_score_column_index = self._list_column_names.index(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE[
                self._index_tuple.OPTION_NAME])

        self._int_scores_time_series_overall_score_column_index = self._list_column_names.index(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE[
                self._index_tuple.OPTION_NAME])

    def _init_watch_list_column_names(self) -> None:
        """Cache score table column names using their resolved positions."""
        self._str_scores_time_series_quote_isin_column_name = (
            self._list_column_names)[self._int_scores_time_series_quote_isin_column_index]

        self._str_scores_time_series_analyst_score_column_name =(
            self._list_column_names)[self._int_scores_time_series_analyst_score_column_index]

        self._str_scores_time_series_derivate_score_column_name = (
            self._list_column_names)[self._int_scores_time_series_derivate_score_column_index]

        self._str_scores_time_series_fundamentals_score_column_name = (
            self._list_column_names)[self._int_scores_time_series_fundamentals_score_column_index]

        self._str_scores_time_series_performance_score_column_name = (
            self._list_column_names)[ self._int_scores_time_series_performance_score_column_index]

        self._str_scores_time_series_overall_score_column_name = (
            self._list_column_names)[self._int_scores_time_series_overall_score_column_index]

    # Database configuration
    def set_working_directory(self, str_working_directory: str) -> None:
        """Set the existing working directory used for the SQLite database."""

        if not str_working_directory:
            raise ValueError(
                f"{self.set_working_directory.__name__}: the working directory input is empty!"
            )

        if not isinstance(str_working_directory, str):
            raise ValueError(
                f"{self.set_working_directory.__name__}: "
                f"the working directory input {str_working_directory} must be a string!"
            )

        if not os.path.isdir(str_working_directory):
            raise FileNotFoundError(
                f"{self.set_working_directory.__name__}: "
                f"the working directory {str_working_directory} does not exist!"
            )

        self._my_file.set_directory(str_working_directory)

    # Table metadata
    def get_entire_data_base_file_name(self) -> str:
        """Return the full path of the score database file."""
        return self._my_file.get_entire_file_name

    def get_table_column_names(self) -> list:
        """Return the score table's column names in table order."""
        return self._list_column_names

    # Refresh stored scores from the ranking database
    def update_all_score_values(self) -> None:
        """Refresh each score history from the configured ranking database."""
        self._my_table_sql_scores_time_series.update_analyst_score_values(self._str_ranking_data_base_file_name,
                                                                           self._ranking_table_name)

        self._my_table_sql_scores_time_series.update_derivate_score_values(self._str_ranking_data_base_file_name,
                                                                           self._ranking_table_name)

        self._my_table_sql_scores_time_series.update_fundamental_score_values(self._str_ranking_data_base_file_name,
                                                                            self._ranking_table_name)

        self._my_table_sql_scores_time_series.update_performance_score_values(self._str_ranking_data_base_file_name,
                                                                               self._ranking_table_name)

        self._my_table_sql_scores_time_series.update_overall_score_values(self._str_ranking_data_base_file_name,
                                                                               self._ranking_table_name)

    # Score history access and trend analysis
    def get_score_lists_per_isin(self, str_isin: str) -> dict[str, list]:
        """Return one ISIN's score histories keyed by score column, newest first."""
        return self._my_table_sql_scores_time_series.get_score_lists_per_isin(str_isin)

    def _get_score_trends(self, dict_score_series: dict[str, list], str_results_file_name: str | None = None,
        ) -> dict[str, dict]:
        """Fit each ISIN's history, marking series below the configured length insufficient.

        If *str_results_file_name* is provided, also write the result mapping
        as formatted JSON beside the database file.
        """
        result = {}
        for str_isin, list_scores in dict_score_series.items():
            if (
                isinstance(list_scores, (list, tuple))
                and len(list_scores) >= myScoresTimeSeriesDefinitions.INT_MIN_LENGTH_SCORE_DATA_SET
            ):
                result[str_isin] = fit_score_series(list_scores)

            else:
                result[str_isin] = {
                    'classification': 'insufficient_data',
                    'slope': None,
                    'r_squared': None,
                    'change_point': None,
                    'score': None,
                }

        if str_results_file_name is not None:
            str_results_file = os.path.join(
                os.path.dirname(self._my_file.get_entire_file_name),
                str_results_file_name,
            )

            with open(str_results_file, 'w', encoding='utf-8') as file_results:
                json.dump(result, file_results, indent=2, ensure_ascii=False)
        return result

    def get_analyst_score_trends(self) -> dict[str, dict]:
        """Analyze each ISIN's ``analyst_score`` history and return its fit.

        Histories shorter than ``INT_MIN_LENGTH_SCORE_DATA_SET`` are returned
        with ``classification='insufficient_data'`` and ``None`` for the
        numeric metrics. Eligible histories are delegated to
        :func:`mytimeseries.myTimeSeriesEvaluation.fit_score_series`.
        The result maps each ISIN to its
        ``classification``, overall ``slope``, selected-model ``r_squared``,
        optional ``change_point``, and a ``score_value`` calculated from those
        metrics. The meanings and index conventions of the fit fields are
        documented by that function.

        Each ISIN's result is stored as JSON in the table's
        ``analyst_score_eval`` column and exported with its score value to
        ``analyst_results.txt`` beside the database file.
        """
        dict_results = self._get_score_trends(
            self._my_table_sql_scores_time_series.get_analyst_score_series(),
        )

        self._my_table_sql_scores_time_series.update_analyst_score_evaluations(dict_results)
        self._my_table_sql_differential_ranking_watch_list.update_differential_ranking_watch_list_analyst_score()

        return dict_results

    def get_derivate_score_trends(self) -> dict[str, dict]:
        """Analyze derivative-score histories and store each fit in SQLite.

        Each ISIN's result is stored as JSON in the table's
        ``derivate_score_eval`` column.
        """
        dict_results = self._get_score_trends(
            self._my_table_sql_scores_time_series.get_derivate_score_series(),
        )
        self._my_table_sql_scores_time_series.update_derivate_score_evaluations(dict_results)
        self._my_table_sql_differential_ranking_watch_list.update_differential_ranking_watch_list_derivate_score()

        return dict_results

    def get_fundamental_score_trends(self) -> dict[str, dict]:
        """Analyze fundamental-score histories and store each fit in SQLite.

        Each ISIN's result is stored as JSON in the table's
        ``fundamentals_score_eval`` column.
        """
        dict_results = self._get_score_trends(
            self._my_table_sql_scores_time_series.get_fundamental_score_series(),
        )
        self._my_table_sql_scores_time_series.update_fundamental_score_evaluations(dict_results)
        self._my_table_sql_differential_ranking_watch_list.update_differential_ranking_watch_list_fundamentals_score()

        return dict_results

    def get_performance_score_trends(self) -> dict[str, dict]:
        """Analyze performance-score histories and store each fit in SQLite.

        Each ISIN's result is stored as JSON in the table's
        ``performance_score_eval`` column.
        """
        dict_results = self._get_score_trends(
            self._my_table_sql_scores_time_series.get_performance_score_series(),
        )
        self._my_table_sql_scores_time_series.update_performance_score_evaluations(dict_results)
        self._my_table_sql_differential_ranking_watch_list.update_differential_ranking_watch_list_performance_score()

        return dict_results

    def get_overall_score_trends(self) -> dict[str, dict]:
        """Analyze overall-score histories and store each fit in SQLite.

        Each ISIN's result is stored as JSON in the table's
        ``overall_score_eval`` column.
        """
        dict_results = self._get_score_trends(
            self._my_table_sql_scores_time_series.get_overall_score_series(),
        )
        self._my_table_sql_scores_time_series.update_overall_score_evaluations(dict_results)
        self._my_table_sql_differential_ranking_watch_list.update_differential_ranking_watch_list_overall_score()
        self._my_table_sql_differential_ranking_watch_list.recalculate_differential_ranking_watch_list_overall_score()

        return dict_results

    # Condensed score summaries
    def get_score_value_one_five_twenty_delta_one_per_isin(self, str_isin: str) -> dict:
        """Return selected score values and one-step deltas for a single ISIN."""

        result: dict = {}

        _dict_scores: dict = self.get_score_lists_per_isin(str_isin)

        if _dict_scores.__len__() == 0:

            return {}

        else:

            _analyst: list = _dict_scores[self._str_scores_time_series_analyst_score_column_name]

            _derivate: list = _dict_scores[self._str_scores_time_series_derivate_score_column_name]

            _fundamentals: list = _dict_scores[self._str_scores_time_series_fundamentals_score_column_name]

            _performance: list = _dict_scores[self._str_scores_time_series_performance_score_column_name]

            _overall: list = _dict_scores[self._str_scores_time_series_overall_score_column_name]

            result[self._str_scores_time_series_analyst_score_column_name] = (
                get_score_value_one_five_twenty_delta_one(_analyst))

            result[self._str_scores_time_series_derivate_score_column_name] = (
                get_score_value_one_five_twenty_delta_one(_derivate))

            result[self._str_scores_time_series_fundamentals_score_column_name] = (
                get_score_value_one_five_twenty_delta_one(_fundamentals))

            result[self._str_scores_time_series_performance_score_column_name] = (
                get_score_value_one_five_twenty_delta_one(_performance))

            result[self._str_scores_time_series_overall_score_column_name] = (
                get_score_value_one_five_twenty_delta_one(_overall))

        return result

    def close_scores_time_series(self) -> None:

        self._my_table_sql_scores_time_series.close_sql_data_base()
        self._my_table_sql_differential_ranking_watch_list.close_sql_data_base()
        self._my_file.close()


