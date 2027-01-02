"""High-level API for the sectors time-series component."""

import dataclasses
import logging
import os
from typing import Optional

from mytuple import myTuple
from mydatabase import mySQLDataBase
from myfilebase import myFileBase
from mytimeseries import mySectorsTimeSeriesDefinitions
from mytimeseries import myTableSQLSectorsTimeSeries

_logger: logging.Logger = logging.getLogger(__name__)


@dataclasses.dataclass(init=False)
class MySectorsTimeSeries(mySQLDataBase.MySQLDataBase):
    """Orchestrates sector time-series data: file handling, SQL access, and updates."""

    # FileBase
    _my_file: myFileBase.MyFileBase = dataclasses.field(repr=False, default_factory=type(myFileBase.MyFileBase))

    # SQL Table Static Watch List
    _my_table_sql_sectors_time_series: myTableSQLSectorsTimeSeries.MyTableSQLSectorsTimeSeries = (
        dataclasses.field(repr=False, default_factory=type(myTableSQLSectorsTimeSeries.MyTableSQLSectorsTimeSeries))
    )

    # Column indices
    _int_sectors_time_series_sector_name_column_index: int = dataclasses.field(repr=False, default=0)
    _int_sectors_time_series_quote_numbers_column_index: int = dataclasses.field(repr=False, default=0)
    _int_sectors_time_series_change_percent_column_index: int = dataclasses.field(repr=False, default=0)
    _int_sectors_time_series_twenty_day_change_percent_json_array_column_index: int = dataclasses.field(
        repr=False, default=0
    )

    _str_sectors_time_series_sector_name_column_name: str = dataclasses.field(repr=False, default='')
    _str_sectors_time_series_quote_numbers_column_name: str = dataclasses.field(repr=False, default='')
    _str_sectors_time_series_change_percent_column_name: str = dataclasses.field(repr=False, default='')
    _str_sectors_time_series_twenty_day_change_percent_json_array_column_name: str = dataclasses.field(
        repr=False, default=''
    )

    _list_column_names: list = dataclasses.field(repr=False, default_factory=list)

    _int_num_columns: int = dataclasses.field(repr=False, default=0)

    _list_sectors_tuples: list[tuple[str, int]] = dataclasses.field(repr=False, default_factory=list)

    _list_change_percent_tuples: list[tuple] = dataclasses.field(repr=False, default_factory=list)

    _list_sectors: list = dataclasses.field(repr=False, default_factory=list)

    _float_average_change_percent_all_sectors: float = dataclasses.field(repr=False, default=0)

    _int_num_sectors: int = dataclasses.field(repr=False, default=0)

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

            self._my_file.set_directory(mySectorsTimeSeriesDefinitions.STR_DATA_BASE_DIR_NAME)

        # init data base filename
        if str_data_base_filename is not None:

            self._my_file.set_file_name(str_data_base_filename)

        else:

            self._my_file.set_file_name(mySectorsTimeSeriesDefinitions.STR_DATA_BASE_FILE_NAME)

        self._list_column_names = []

        # SQL Data Base Name
        self.set_sql_data_base_name(self._my_file.get_entire_file_name)

        # SQL Data Base Connection Settings
        self.set_sql_connection_timeout(mySectorsTimeSeriesDefinitions.DATA_BASE_TIMEOUT)

        self.set_sql_connection_uri(mySectorsTimeSeriesDefinitions.DATA_BASE_CONNECTION_URI)

        # Open SQL DataBase
        self.open_sql_data_base()

        self._my_table_sql_sectors_time_series = myTableSQLSectorsTimeSeries.MyTableSQLSectorsTimeSeries(
            self._my_sql_connection,
            self._my_sql_cursor)

        self._list_column_names = self._my_table_sql_sectors_time_series.get_column_names()

        if self._list_column_names.__len__() == 0:

            self._list_column_names = mySectorsTimeSeriesDefinitions.LIST_SECTORS_TIME_SERIES_COLUMN_NAMES

        self._int_num_columns = self._list_column_names.__len__()

        self._init_watch_list_column_indices()

        self._init_watch_list_column_names()

        self._list_sectors_tuples = mySectorsTimeSeriesDefinitions.LIST_INIT_SECTOR_TUPLES

        self._extract_sector_names_from_list_of_tuples()

    def _init_watch_list_column_indices(self) -> None:
        """Resolve sector table column positions from their definitions."""
        self._int_sectors_time_series_sector_name_column_index = self._list_column_names.index(
            mySectorsTimeSeriesDefinitions.TUPLE_SECTORS_TIME_SERIES_SECTORS[
                self._index_tuple.OPTION_NAME])

        self._int_sectors_time_series_quote_numbers_column_index = self._list_column_names.index(
            mySectorsTimeSeriesDefinitions.TUPLE_SECTORS_TIME_SERIES_QUOTE_NUMBERS[
                self._index_tuple.OPTION_NAME])

        self._int_sectors_time_series_change_percent_column_index = self._list_column_names.index(
            mySectorsTimeSeriesDefinitions.TUPLE_SECTORS_TIME_SERIES_CHANGE_PERCENT[
                self._index_tuple.OPTION_NAME])

        self._int_sectors_time_series_twenty_day_change_percent_json_array_column_index = self._list_column_names.index(
            mySectorsTimeSeriesDefinitions.TUPLE_SECTORS_TIME_SERIES_TWENTY_DAY_CHANGE_PERCENT_JSON_ARRAY[
                self._index_tuple.OPTION_NAME])

    def _init_watch_list_column_names(self) -> None:
        """Cache sector table column names using their resolved positions."""
        self._str_sectors_time_series_sector_name_column_name = (
            self._list_column_names)[self._int_sectors_time_series_sector_name_column_index]

        self._str_sectors_time_series_quote_numbers_column_name =(
            self._list_column_names)[self._int_sectors_time_series_quote_numbers_column_index]

        self._str_sectors_time_series_change_percent_column_name = (
            self._list_column_names)[self._int_sectors_time_series_change_percent_column_index]

        self._str_sectors_time_series_twenty_day_change_percent_json_array_column_name = (
            self._list_column_names)[self._int_sectors_time_series_twenty_day_change_percent_json_array_column_index]

    def _extract_sector_names_from_list_of_tuples(self) -> None:
        """Build the sector-name list used when inserting new table rows."""
        self._list_sectors = [text for text, number in self._list_sectors_tuples if text != ""]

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
        """Return the full path of the sector database file."""
        return self._my_file.get_entire_file_name

    def get_table_column_names(self) -> list:
        """Return the sector table's column names in table order."""
        return self._list_column_names

    def get_table_data(self) -> list:
        """Return sector rows ordered by their current change percentage."""
        return self._my_table_sql_sectors_time_series.get_table_all_data_ordered()

    def get_table_data_plus_headline(self) -> list:
        """Return the table header, a totals row, and all sector rows."""

        headline = []

        if isinstance(self._my_table_sql_sectors_time_series.get_column_names(), list):

            if all(isinstance(x, str) for x in self._my_table_sql_sectors_time_series.get_column_names()):

                headline = [tuple(self._my_table_sql_sectors_time_series.get_column_names())]

        self.get_sum_quotes_all_sectors()

        self.get_average_change_percent_all_sectors()

        data = self.get_table_data()

        data.insert(0, ('Total', self._int_num_sectors, self._float_average_change_percent_all_sectors, ''))

        data.insert(0, headline[0])

        return data

    # Aggregate values
    def get_average_change_percent_all_sectors(self) -> float:
        """Return the mean change percent across sectors with a non-zero value."""
        self._float_average_change_percent_all_sectors = self._my_table_sql_sectors_time_series.get_global_average_change_percent()

        return self._float_average_change_percent_all_sectors

    def get_sum_quotes_all_sectors(self) -> int:
        """Return the total quote count across all stored sectors."""
        self._int_num_sectors = self._my_table_sql_sectors_time_series.get_global_sum_all_sectors()

        return self._int_num_sectors

    # Update inputs
    def set_list_sector_tuples(self, list_sector_tuples: list[tuple[str, int]]) -> None:
        """Set the list of sector tuples (name, quote_count), filtering out empty names."""

        # Remove tuples with empty str
        list_sector_tuples = [tup for tup in list_sector_tuples if tup[0] != ""]

        if not list_sector_tuples:
            raise ValueError(
                f"{self.set_list_sector_tuples.__name__}: the list providing the sectors is empty!"
            )

        self._list_sectors_tuples = list_sector_tuples
        self._extract_sector_names_from_list_of_tuples()

    def set_list_sector_percent_changes_tuples(self, list_change_percent: list[tuple]) -> None:
        """Set sector change-percent updates for the next database write."""
        self._list_change_percent_tuples = list_change_percent

    # Persist updates
    def update_sectors(self) -> None:
        """Insert sectors and update their current quote counts."""
        self._my_table_sql_sectors_time_series.update_sectors(self._list_sectors)

        self._my_table_sql_sectors_time_series.update_number_quotations(self._list_sectors_tuples)

    def update_change_percent(self)  -> None:
        """Persist current sector change percentages and their history."""
        self._my_table_sql_sectors_time_series.update_change_percent(self._list_change_percent_tuples)

    def close_sectors_time_series(self) -> None:

        self._my_table_sql_sectors_time_series.close_sql_data_base()
        self._my_file.close()

