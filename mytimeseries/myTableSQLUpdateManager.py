"""SQL operations for the update-manager SQLite table that controls daily update permissions."""

import dataclasses
import logging
import sqlite3
from datetime import date, timedelta

from mydatabase import myTableSQL
from mytimeseries import myUpdateManagerDefinitions

_logger: logging.Logger = logging.getLogger(__name__)


@dataclasses.dataclass(init=False)
class MyTableSQLUpdateManager(myTableSQL.MyTableSQL):
    """Manages the update-manager table that tracks the last update date."""

    _dict_table_settings: dict[str, tuple] = dataclasses.field(repr=False, default=dict[str, tuple])

    # Column indices
    _int_update_manager_date_column_index: int = dataclasses.field(repr=False, default=0)

    # Column names
    _str_update_manager_date_column_name: str = dataclasses.field(repr=False, default='')

    # Value
    _str_update_manager_date_value: str = dataclasses.field(repr=False, default='')

    # Date from today
    _str_today_iso_format: str = dataclasses.field(repr=False, default='')

    def __init__(self, the_sql_connection: sqlite3.Connection,
                 the_sql_cursor: sqlite3.Cursor) -> None:
        super().__init__(the_sql_connection, the_sql_cursor)

        self._dict_table_settings = {}

        # SQL Data Base Scheme
        self.set_sql_data_base_schema(myUpdateManagerDefinitions.STR_DATA_BASE_SCHEMA_NAME)

        # SQL Table Name
        self.set_table_name(myUpdateManagerDefinitions.STR_DATA_BASE_TABLE_NAME)

        # today
        self._str_today_iso_format = date.today().isoformat()

        # column sectors name
        my_special_tuple = myUpdateManagerDefinitions.TUPLE_UPDATE_MANAGER_DATE

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # SQL Data Base Column Settings
        self.set_dict_table_settings(self._dict_table_settings)

        # check Watch exists
        self._str_some_table_column_name = self.get_column_name_from_dict(
            myUpdateManagerDefinitions.TUPLE_UPDATE_MANAGER_DATE)

        self._bool_sql_data_base_table = (self.check_sql_data_base_table_exists() and
                                      self.check_sql_data_base_table_column_name(self._str_some_table_column_name) and
                                      self.check_sql_data_base_table_is_not_empty())

        self._init_update_manager_columns()

        if not self._bool_sql_data_base_table:

            self.create_sql_data_base_table()

            self.set_update_date_initial()

    def _init_update_manager_columns(self) -> None:

        self._str_update_manager_date_column_name = self.get_column_name_from_dict(
            myUpdateManagerDefinitions.TUPLE_UPDATE_MANAGER_DATE)

        self._int_update_manager_date_column_index = self.get_column_index_from_list(
            myUpdateManagerDefinitions.TUPLE_UPDATE_MANAGER_DATE)

    def get_update_date(self) -> str:
        """Return the stored update date as an ISO-formatted string."""

        _str_text = (
            f'SELECT {self._str_update_manager_date_column_name} '
            f'FROM {self._str_sql_schema}.{self._str_table_name} '
            f'WHERE ROWID = 1'
        )

        _result: str = ''

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(_str_text)
                _row = self._my_sql_cursor.fetchone()
                if _row:
                    _result = _row[0]
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.get_update_date.__name__, err, _str_text
                )
                raise

        return _result

    def set_update_date(self) -> None:
        """Update the stored date to today's ISO date."""

        _str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {self._str_update_manager_date_column_name} = ? '
            f'WHERE ROWID = ?'
        )

        _data = (self._str_today_iso_format, 1)

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(_str_text, _data)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.set_update_date.__name__, err, _str_text
                )
                raise

    def check_update_time_series_permission(self) -> bool:
        """Return True if today's date is after the stored update date."""
        return self._str_today_iso_format > str(self.get_update_date())

    def set_update_date_initial(self) -> None:
        """Insert yesterday's date as the initial update date (so the first run is allowed)."""

        _data = (date.today() - timedelta(days=1)).isoformat()

        _str_text = (
            f'INSERT OR REPLACE '
            f'INTO {self._str_sql_schema}.{self._str_table_name} (ROWID, {self._str_update_manager_date_column_name}) '
            f'VALUES (1, ?)'
        )

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(_str_text, (_data,))
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.set_update_date_initial.__name__, err, _str_text
                )
                raise
