"""High-level API for the scores time-series component."""

import dataclasses
import logging
import os
from typing import Optional

from mytuple import myTuple
from mydatabase import mySQLDataBase
from myfilebase import myFileBase
from mytimeseries import myScoresTimeSeriesDefinitions
from mytimeseries import myTableSQLScoresTimeSeries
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

    if _list_scores is None:
        return {}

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
        if _list_scores[0] != 0:
            result['d1'] = round((_list_scores[0] - _list_scores[1]) / abs(_list_scores[0]) * 100, 2)
        else:
            result['d1'] = 0

    return result


@dataclasses.dataclass(init=False)
class MyScoresTimeSeries(mySQLDataBase.MySQLDataBase):
    """Orchestrates score time-series data: file handling, SQL access, and score updates."""

    # Tuple Definition
    _index_tuple: myTuple.MyTuple = dataclasses.field(repr=False, default_factory=type(myTuple.MyTuple))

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


    def _init_watch_list_column_indices(self) -> None:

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

    def get_entire_data_base_file_name(self) -> str:

        return self._my_file.get_entire_file_name

    def get_table_column_names(self) -> list:

        return self._list_column_names

    def update_all_score_values(self) -> None:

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

    def set_working_directory(self, str_working_directory: str) -> None:
        """Set the working directory for the SQLite database file."""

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

    def get_score_lists_per_isin(self, str_isin: str) -> list:

        return self._my_table_sql_scores_time_series.get_score_lists_per_isin(str_isin)

    def get_score_value_one_five_twenty_delta_one_per_isin(self, str_isin: str) -> dict:

        result: dict = {}

        _list_scores: list = self.get_score_lists_per_isin(str_isin)

        if _list_scores.__len__() == 0:

            return {}

        else:

            if _list_scores.__len__() >= self._int_scores_time_series_overall_score_column_index - 1:

                _analyst: list = _list_scores[self._int_scores_time_series_analyst_score_column_index - 1]

                _derivate: list = _list_scores[self._int_scores_time_series_derivate_score_column_index - 1]

                _fundamentals: list = _list_scores[self._int_scores_time_series_fundamentals_score_column_index - 1]

                _performance: list = _list_scores[self._int_scores_time_series_performance_score_column_index - 1]

                _overall: list = _list_scores[self._int_scores_time_series_overall_score_column_index - 1]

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


