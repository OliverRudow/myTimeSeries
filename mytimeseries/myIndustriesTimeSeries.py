"""High-level API for the industries time-series component."""

import dataclasses
import logging
import os
from typing import Optional

from mytuple import myTuple
from mydatabase import mySQLDataBase
from myfilebase import myFileBase
from mytimeseries import myIndustriesTimeSeriesDefinitions, myScoresTimeSeriesDefinitions
from myTimeSeriesEvaluation import (
    fit_score_series
)
from mytimeseries import myTableSQLIndustriesTimeSeries

_logger: logging.Logger = logging.getLogger(__name__)


@dataclasses.dataclass(init=False)
class MyIndustriesTimeSeries(mySQLDataBase.MySQLDataBase):
    """Orchestrates industry time-series data: file handling, SQL access, and updates."""

    # FileBase
    _my_file: myFileBase.MyFileBase = dataclasses.field(repr=False, default_factory=type(myFileBase.MyFileBase))

    # SQL Table Static Watch List
    _my_table_sql_industries_time_series: myTableSQLIndustriesTimeSeries.MyTableSQLIndustriesTimeSeries = (
        dataclasses.field(repr=False, default_factory=type(myTableSQLIndustriesTimeSeries.MyTableSQLIndustriesTimeSeries))
    )

    # Column indices
    _int_industries_time_series_industries_name_column_index: int = dataclasses.field(repr=False, default=0)
    _int_industries_time_series_quote_numbers_column_index: int = dataclasses.field(repr=False, default=0)
    _int_industries_time_series_change_percent_column_index: int = dataclasses.field(repr=False, default=0)
    _int_industries_time_series_twenty_day_change_percent_json_array_column_index: int = dataclasses.field(
        repr=False, default=0
    )

    _str_industries_time_series_industries_name_column_name: str = dataclasses.field(repr=False, default='')
    _str_industries_time_series_quote_numbers_column_name: str = dataclasses.field(repr=False, default='')
    _str_industries_time_series_change_percent_column_name: str = dataclasses.field(repr=False, default='')
    _str_industries_time_series_twenty_day_change_percent_json_array_column_name: str = dataclasses.field(
        repr=False, default=''
    )

    _list_column_names: list = dataclasses.field(repr=False, default_factory=list)

    _int_num_columns: int = dataclasses.field(repr=False, default=0)

    _list_industries_tuples: list[tuple[str, int]] = dataclasses.field(repr=False, default_factory=list)

    _list_change_percent_tuples: list[tuple] = dataclasses.field(repr=False, default_factory=list)

    _list_industries: list = dataclasses.field(repr=False, default_factory=list)

    _float_average_change_percent_all_industries: float = dataclasses.field(repr=False, default=0)

    _int_num_industries: int = dataclasses.field(repr=False, default=0)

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

            self._my_file.set_directory(myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_DIR_NAME)

        # init data base filename
        if str_data_base_filename is not None:

            self._my_file.set_file_name(str_data_base_filename)

        else:

            self._my_file.set_file_name(myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_FILE_NAME)

        self._list_column_names = []

        # SQL Data Base Name
        self.set_sql_data_base_name(self._my_file.get_entire_file_name)

        # SQL Data Base Connection Settings
        self.set_sql_connection_timeout(myIndustriesTimeSeriesDefinitions.DATA_BASE_TIMEOUT)

        self.set_sql_connection_uri(myIndustriesTimeSeriesDefinitions.DATA_BASE_CONNECTION_URI)

        # Open SQL DataBase
        self.open_sql_data_base()

        self._my_table_sql_industries_time_series = myTableSQLIndustriesTimeSeries.MyTableSQLIndustriesTimeSeries(
            self._my_sql_connection,
            self._my_sql_cursor)

        self._list_column_names = self._my_table_sql_industries_time_series.get_column_names()

        if self._list_column_names.__len__() == 0:

            self._list_column_names = myIndustriesTimeSeriesDefinitions.LIST_INDUSTRIES_TIME_SERIES_COLUMN_NAMES

        self._int_num_columns = self._list_column_names.__len__()

        self._init_watch_list_column_indices()

        self._init_watch_list_column_names()

        self._list_industries_tuples = myIndustriesTimeSeriesDefinitions.LIST_INIT_INDUSTRIES_TUPLES

        self._extract_industries_names_from_list_of_tuples()

    def _init_watch_list_column_indices(self) -> None:
        """Resolve industry table column positions from their definitions."""
        self._int_industries_time_series_industries_name_column_index = self._list_column_names.index(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_INDUSTRIES[
                self._index_tuple.OPTION_NAME])

        self._int_industries_time_series_quote_numbers_column_index = self._list_column_names.index(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_QUOTE_NUMBERS[
                self._index_tuple.OPTION_NAME])

        self._int_industries_time_series_change_percent_column_index = self._list_column_names.index(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_CHANGE_PERCENT[
                self._index_tuple.OPTION_NAME])

        self._int_industries_time_series_twenty_day_change_percent_json_array_column_index = self._list_column_names.index(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_TWENTY_DAY_CHANGE_PERCENT_JSON_ARRAY[
                self._index_tuple.OPTION_NAME])

    def _init_watch_list_column_names(self) -> None:
        """Cache industry table column names using their resolved positions."""
        self._str_industries_time_series_industries_name_column_name = (
            self._list_column_names)[self._int_industries_time_series_industries_name_column_index]

        self._str_industries_time_series_quote_numbers_column_name =(
            self._list_column_names)[self._int_industries_time_series_quote_numbers_column_index]

        self._str_industries_time_series_change_percent_column_name = (
            self._list_column_names)[self._int_industries_time_series_change_percent_column_index]

        self._str_industries_time_series_twenty_day_change_percent_json_array_column_name = (
            self._list_column_names)[self._int_industries_time_series_twenty_day_change_percent_json_array_column_index]

    def _extract_industries_names_from_list_of_tuples(self) -> None:
        """Build the industry-name list used when inserting new table rows."""
        self._list_industries = [text for text, number in self._list_industries_tuples if text != ""]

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

    # Table access
    def get_entire_data_base_file_name(self) -> str:
        """Return the full path of the industry database file."""
        return self._my_file.get_entire_file_name

    def get_table_column_names(self) -> list:
        """Return the industry table's column names in table order."""
        return self._list_column_names

    def get_table_data(self) -> list:
        """Return industry rows ordered by their current change percentage."""
        return self._my_table_sql_industries_time_series.get_table_all_data_ordered()

    def get_table_data_plus_headline(self) -> list:
        """Return the table header, a totals row, and all industry rows."""

        headline = []

        if isinstance(self._my_table_sql_industries_time_series.get_column_names(), list):

            if all(isinstance(x, str) for x in self._my_table_sql_industries_time_series.get_column_names()):

                headline = [tuple(self._my_table_sql_industries_time_series.get_column_names())]

        self.get_sum_quotes_all_industries()

        self.get_average_change_percent_all_industries()

        data = self.get_table_data()

        data.insert(0, ('Total', self._int_num_industries, self._float_average_change_percent_all_industries, ''))

        data.insert(0, headline[0])

        return data

    # Aggregate values
    def get_average_change_percent_all_industries(self) -> float:
        """Return the mean change percent across industries with a non-zero value."""
        self._float_average_change_percent_all_industries = self._my_table_sql_industries_time_series.get_global_average_change_percent()

        return self._float_average_change_percent_all_industries

    def get_sum_quotes_all_industries(self) -> int:
        """Return the total quote count across all stored industries."""
        self._int_num_industries = self._my_table_sql_industries_time_series.get_global_sum_all_industries()

        return self._int_num_industries

    # Update inputs
    def set_list_industries_tuples(self, list_industries_tuples: list[tuple[str, int]]) -> None:
        """Set the list of industry tuples (name, quote_count), filtering out empty names."""

        # Remove tuples with empty str
        list_industries_tuples = [tup for tup in list_industries_tuples if tup[0] != ""]

        if not list_industries_tuples:
            raise ValueError(
                f"{self.set_list_industries_tuples.__name__}: the list providing the industries is empty!"
            )

        self._list_industries_tuples = list_industries_tuples
        self._extract_industries_names_from_list_of_tuples()

    def set_list_industries_percent_changes_tuples(self, list_change_percent: list[tuple]) -> None:
        """Set industry change-percent updates for the next database write."""
        self._list_change_percent_tuples = list_change_percent

    # Persist updates
    def update_industries(self) -> None:
        """Insert industries and update their current quote counts."""
        self._my_table_sql_industries_time_series.update_industries(self._list_industries)

        self._my_table_sql_industries_time_series.update_number_quotations(self._list_industries_tuples)

    def update_change_percent(self)  -> None:
        """Persist current industry change percentages and their history."""
        self._my_table_sql_industries_time_series.update_change_percent(self._list_change_percent_tuples)

    def get_industries_time_series_trends(self, str_industrie: str) -> dict[str, dict]:
        """Analyze fundamental-score histories and store each fit in SQLite.

        Each ISIN's result is stored as JSON in the table's
        ``fundamentals_score_eval`` column.
        """
        print(self._my_table_sql_industries_time_series.get_time_series_list_per_industrie(str_industrie))

        dict_results = self._get_score_trends(self._my_table_sql_industries_time_series.get_time_series_list_per_industrie(str_industrie))

        return dict_results

    def _get_score_trends(self, dict_score_series: dict[str, list]) -> dict[str, dict]:
        """Fit each ISIN's history, marking series below the configured length insufficient."""
        result = {}
        for str_industries, list_scores in dict_score_series.items():

            print(str_industries)
            print(list_scores)


            if (
                    isinstance(list_scores, (list, tuple))
                    and len(list_scores) >= myScoresTimeSeriesDefinitions.INT_MIN_LENGTH_SCORE_DATA_SET
            ):
                print('pimmel')
                result[str_industries] = fit_score_series(list_scores)

            else:
                result[str_industries] = {
                    'classification': 'insufficient_data',
                    'slope': None,
                    'r_squared': None,
                    'change_point': None,
                    'score': None,
                }

        return result

    def close_industries_time_series(self) -> None:

        self._my_table_sql_industries_time_series.close_sql_data_base()
        self._my_file.close()


