"""SQL operations for the industries time-series SQLite table."""

import dataclasses
import logging
import sqlite3
from ast import literal_eval

from mydatabase import myTableSQL
from mytimeseries import myIndustriesTimeSeriesDefinitions

_logger: logging.Logger = logging.getLogger(__name__)


@dataclasses.dataclass(init=False)
class MyTableSQLIndustriesTimeSeries(myTableSQL.MyTableSQL):
    """Manages SQL operations for the industries time-series table in SQLite."""

    _str_static_watch_list_name: str = dataclasses.field(repr=False, default='')

    _dict_table_settings: dict[str, tuple] = dataclasses.field(repr=False, default=dict[str, tuple])

    # Column indices
    _int_industries_time_series_industries_name_column_index: int = dataclasses.field(repr=False, default=0)
    _int_industries_time_series_quote_numbers_column_index: int = dataclasses.field(repr=False, default=0)
    _int_industries_time_series_change_percent_column_index: int = dataclasses.field(repr=False, default=0)
    _int_industries_time_series_twenty_day_change_percent_json_array_column_index: int = dataclasses.field(
        repr=False, default=0
    )

    # Column names
    _str_industries_time_series_industries_name_column_name: str = dataclasses.field(repr=False, default='')
    _str_industries_time_series_quote_numbers_column_name: str = dataclasses.field(repr=False, default='')
    _str_industries_time_series_change_percent_column_name: str = dataclasses.field(repr=False, default='')
    _str_industries_time_series_twenty_day_change_percent_json_array_column_name: str = dataclasses.field(
        repr=False, default=''
    )

    # Table schema and column metadata
    def __init__(self, the_sql_connection: sqlite3.Connection,
                 the_sql_cursor: sqlite3.Cursor) -> None:
        super().__init__(the_sql_connection, the_sql_cursor)

        self._dict_table_settings = {}

        # SQL Data Base Scheme
        self.set_sql_data_base_schema(myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_SCHEMA_NAME)

        # SQL Table Name
        self.set_table_name(myIndustriesTimeSeriesDefinitions.STR_DATA_BASE_TABLE_NAME)

        # column sectors name
        my_special_tuple = myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_INDUSTRIES

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column quote numbers
        my_special_tuple =myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_QUOTE_NUMBERS

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column quote numbers
        my_special_tuple = myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_CHANGE_PERCENT

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column json array
        my_special_tuple = myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_TWENTY_DAY_CHANGE_PERCENT_JSON_ARRAY

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # SQL Data Base Column Settings
        self.set_dict_table_settings(self._dict_table_settings)

        # check Watch exists
        self._str_some_table_column_name = self.get_column_name_from_dict(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_INDUSTRIES)

        self._bool_sql_data_base_table = (self.check_sql_data_base_table_exists() and
                                      self.check_sql_data_base_table_column_name(self._str_some_table_column_name) and
                                      self.check_sql_data_base_table_is_not_empty())

        self._init_table_columns()

        if not self._bool_sql_data_base_table:

            self.create_sql_data_base_table()

    def _init_table_columns(self) -> None:
        """Resolve industry table column names and positions from definitions."""
        self._str_industries_time_series_industries_name_column_name = self.get_column_name_from_dict(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_INDUSTRIES)

        self._int_industries_time_series_industries_name_column_index = self.get_column_index_from_list(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_INDUSTRIES)

        self._str_industries_time_series_quote_numbers_column_name = self.get_column_name_from_dict(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_QUOTE_NUMBERS)

        self._int_industries_time_series_quote_numbers_column_index = self.get_column_index_from_list(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_QUOTE_NUMBERS)

        self._str_industries_time_series_change_percent_column_name = self.get_column_name_from_dict(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_CHANGE_PERCENT)

        self._int_industries_time_series_change_percent_column_index = self.get_column_index_from_list(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_CHANGE_PERCENT)

        self._str_industries_time_series_twenty_day_change_percent_json_array_column_name = self.get_column_name_from_dict(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_TWENTY_DAY_CHANGE_PERCENT_JSON_ARRAY)

        self._int_industries_time_series_twenty_day_change_percent_json_array_column_index = self.get_column_index_from_list(
            myIndustriesTimeSeriesDefinitions.TUPLE_INDUSTRIES_TIME_SERIES_TWENTY_DAY_CHANGE_PERCENT_JSON_ARRAY)

    # Write operations
    def update_industries(self, list_industries: list[str]) -> None:
        """Insert or ignore new industries into the time-series table."""

        str_text = (
            f'INSERT OR IGNORE INTO {self._str_sql_schema}.{self._str_table_name} '
            f'({self._str_industries_time_series_industries_name_column_name}) VALUES (?)'
        )

        data = [(industry,) for industry in list_industries]

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.executemany(str_text, data)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_industries.__name__, err, str_text
                )
                raise

    def update_number_quotations(self, list_tuples: list[tuple[str, int]]) -> None:
        """Update the quote numbers for each industry."""

        str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {self._str_industries_time_series_quote_numbers_column_name} = ? '
            f'WHERE {self._str_industries_time_series_industries_name_column_name} = ?'
        )

        data = [(num_quote, industry_name) for industry_name, num_quote in list_tuples]

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.executemany(str_text, data)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_number_quotations.__name__, err, str_text
                )
                raise

    def update_change_percent(self, list_change_percents: list[tuple]) -> None:
        """Update change percent and append to the 20-day JSON array for each industry."""

        str_target_change_col = self._str_industries_time_series_change_percent_column_name
        str_target_array_col = self._str_industries_time_series_twenty_day_change_percent_json_array_column_name
        str_target_id = self._str_industries_time_series_industries_name_column_name
        num_array_fields = myIndustriesTimeSeriesDefinitions.DATA_BASE_INT_NUMBER_PRECEDED_DATA

        str_text = (
            f"UPDATE {self._str_sql_schema}.{self._str_table_name} "
            f"SET "
            f"{str_target_change_col} = ?, "
            f"{str_target_array_col} = ("
            f"  SELECT json_group_array(value) "
            f"  FROM ("
            f"    SELECT ? AS value "
            f"    UNION ALL "
            f"    SELECT value "
            f"    FROM json_each(IFNull({self._str_sql_schema}.{self._str_table_name}.{str_target_array_col}, '[]')) "
            f"    LIMIT {num_array_fields}"
            f"  )"
            f") "
            f"WHERE {str_target_id} = ?"
        )

        data = [(value, value, name) for name, number, value in list_change_percents]

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.executemany(str_text, data)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_change_percent.__name__, err, str_text
                )
                raise

    # Read operations
    def get_table_all_data_ordered(self) -> list[tuple]:
        """Return all rows ordered by change percent descending."""

        str_text = (
            f'SELECT * FROM {self._str_sql_schema}.{self._str_table_name} '
            f'ORDER BY {self._str_industries_time_series_change_percent_column_name} DESC'
        )

        list_result: list[tuple] = []

        if self._get_sql_alive:
            try:
                self._my_sql_cursor.execute(str_text)
                list_result = self._my_sql_cursor.fetchall()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.get_table_all_data_ordered.__name__, err, str_text
                )
                raise

        return list_result

    def get_global_average_change_percent(self) -> float:
        """Return the average change percent across all non-zero industries."""

        _str_change_percent_col = self._str_industries_time_series_change_percent_column_name

        _str_text = (
            f'SELECT ROUND(AVG({_str_change_percent_col}), 2) '
            f'FROM {self._str_sql_schema}.{self._str_table_name} '
            f'WHERE {_str_change_percent_col} <> 0'
        )

        _result: float = 0.0

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(_str_text)
                _rows = self._my_sql_cursor.fetchall()
                if _rows:
                    _result = _rows[0][0]
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.get_global_average_change_percent.__name__, err, _str_text
                )
                raise

        return _result

    def get_global_sum_all_industries(self) -> int:
        """Return the sum of all quote numbers across all industries."""

        _str_num_quotes_col = self._str_industries_time_series_quote_numbers_column_name

        _str_text = (
            f'SELECT SUM({_str_num_quotes_col}) '
            f'FROM {self._str_sql_schema}.{self._str_table_name}'
        )

        _result: int = 0

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(_str_text)
                _rows = self._my_sql_cursor.fetchall()
                if _rows:
                    _result = _rows[0][0]
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.get_global_sum_all_industries.__name__, err, _str_text
                )
                raise

        return _result

    def get_time_series_list_per_industrie(self, str_industrie: str) -> dict[str, list]:
        """Return score histories keyed by their column names for one ISIN."""

        str_industry_column_name = self._str_industries_time_series_industries_name_column_name
        str_industrie_time_series = self._str_industries_time_series_twenty_day_change_percent_json_array_column_name

        str_text = (
            f'SELECT {str_industrie_time_series} '
            f'FROM {self._str_sql_schema}.{self._str_table_name} WHERE {str_industry_column_name} = ?'
        )

        result: dict[str, list] = {str_industrie: []}

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(str_text, (str_industrie,))

                list_result = self._my_sql_cursor.fetchone()

                if list_result is None:
                    return result

                result[str_industrie] = list(literal_eval(list_result[0]))

            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.get_time_series_list_per_industrie.__name__, err, str_text
                )
                raise
        return result

