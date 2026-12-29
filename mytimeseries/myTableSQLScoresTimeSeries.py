"""SQL operations for the scores time-series SQLite table."""

import dataclasses
import json
import logging
import sqlite3
from ast import literal_eval

from mydatabase import myTableSQL
from mytimeseries import myScoresTimeSeriesDefinitions
from mysharesdefinition import myRankingWatchListDefinitions

_logger: logging.Logger = logging.getLogger(__name__)


@dataclasses.dataclass(init=False)
class MyTableSQLScoresTimeSeries(myTableSQL.MyTableSQL):
    """Manages SQL operations for the scores time-series table in SQLite."""

    _str_static_watch_list_name: str = dataclasses.field(repr=False, default='')

    _dict_table_settings: dict[str, tuple] = dataclasses.field(repr=False, default=dict[str, tuple])

    # Column indices
    _int_scores_time_series_quote_isin_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_analyst_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_analyst_score_eval_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_derivate_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_derivate_score_eval_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_fundamentals_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_fundamentals_score_eval_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_performance_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_performance_score_eval_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_overall_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_scores_time_series_overall_score_eval_column_index: int = dataclasses.field(repr=False, default=0)

    # Column names
    _str_scores_time_series_quote_isin_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_analyst_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_analyst_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_derivate_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_derivate_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_fundamentals_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_fundamentals_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_performance_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_performance_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_overall_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_overall_score_eval_column_name: str = dataclasses.field(repr=False, default='')

    # Source column names
    _str_ranking_watch_list_quote_isin_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_analyst_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_derivate_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_fundamentals_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_performance_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_overall_score_column_name: str = dataclasses.field(repr=False, default='')

    # Table setup and compatibility migration
    def __init__(self, the_sql_connection: sqlite3.Connection,
                 the_sql_cursor: sqlite3.Cursor) -> None:
        super().__init__(the_sql_connection, the_sql_cursor)

        self._dict_table_settings = {}

        # SQL Data Base Scheme
        self.set_sql_data_base_schema(myScoresTimeSeriesDefinitions.STR_DATA_BASE_SCHEMA_NAME)

        # SQL Table Name
        self.set_table_name(myScoresTimeSeriesDefinitions.STR_DATA_BASE_TABLE_NAME)

        # column quote isin
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column analyst score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column analyst score eval
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE_EVAL

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column derivate score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column derivate score eval
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE_EVAL

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column fundamentals score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column fundamentals score eval
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE_EVAL

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column performance score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column performance score eval
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE_EVAL

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column overall score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column overall score eval
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE_EVAL

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # SQL Data Base Column Settings
        self.set_dict_table_settings(self._dict_table_settings)

        # check Watch exists
        self._str_some_table_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN)

        self._bool_sql_data_base_table = (self.check_sql_data_base_table_exists() and
                                      self.check_sql_data_base_table_column_name(self._str_some_table_column_name) and
                                      self.check_sql_data_base_table_is_not_empty())

        self._init_table_columns()

        self._init_source_columns()

        if not self._bool_sql_data_base_table:

            self.create_sql_data_base_table()

        self._ensure_score_eval_columns()

    # Add evaluation fields for databases created before trend persistence.
    def _ensure_score_eval_columns(self) -> None:
        """Add evaluation columns when opening an older scores table."""
        self._my_sql_cursor.execute(
            f'PRAGMA {self._str_sql_schema}.table_info({self._str_table_name})'
        )
        set_existing_columns = {row[1] for row in self._my_sql_cursor.fetchall()}
        list_score_eval_columns = [
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE_EVAL,
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE_EVAL,
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE_EVAL,
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE_EVAL,
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE_EVAL,
        ]

        for tuple_column in list_score_eval_columns:
            str_column_name, str_column_type = tuple_column[self._index_tuple.DATA_CONTENT]
            if str_column_name not in set_existing_columns:
                self._my_sql_cursor.execute(
                    f'ALTER TABLE {self._str_sql_schema}.{self._str_table_name} '
                    f'ADD COLUMN {str_column_name} {str_column_type}'
                )
                set_existing_columns.add(str_column_name)

        self._my_sql_connection.commit()

    def _init_table_columns(self) -> None:

        self._str_scores_time_series_quote_isin_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN)

        self._int_scores_time_series_quote_isin_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN)

        self._str_scores_time_series_analyst_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE)

        self._int_scores_time_series_analyst_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE)

        self._str_scores_time_series_analyst_score_eval_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE_EVAL)

        self._int_scores_time_series_analyst_score_eval_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE_EVAL)

        self._str_scores_time_series_derivate_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE)

        self._int_scores_time_series_derivate_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE)

        self._str_scores_time_series_derivate_score_eval_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE_EVAL)

        self._int_scores_time_series_derivate_score_eval_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE_EVAL)

        self._str_scores_time_series_fundamentals_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE)

        self._int_scores_time_series_fundamentals_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE)

        self._str_scores_time_series_fundamentals_score_eval_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE_EVAL)

        self._int_scores_time_series_fundamentals_score_eval_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE_EVAL)

        self._str_scores_time_series_performance_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE)

        self._int_scores_time_series_performance_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE)

        self._str_scores_time_series_performance_score_eval_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE_EVAL)

        self._int_scores_time_series_performance_score_eval_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE_EVAL)

        self._str_scores_time_series_overall_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE)

        self._int_scores_time_series_overall_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE)

        self._str_scores_time_series_overall_score_eval_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE_EVAL)

        self._int_scores_time_series_overall_score_eval_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE_EVAL)

    def _init_source_columns(self) -> None:
        """Resolve source score columns in the ranking database."""
        self._str_ranking_watch_list_quote_isin_column_name = (
            myRankingWatchListDefinitions.TUPLE_RANKING_WATCH_LIST_QUOTE_ISIN[self._index_tuple.DATA_CONTENT][0])

        self._str_ranking_watch_list_analyst_score_column_name = (
            myRankingWatchListDefinitions.TUPLE_RANKING_WATCH_LIST_ANALYST_SCORE[self._index_tuple.DATA_CONTENT][0])

        self._str_ranking_watch_list_derivate_score_column_name = (
            myRankingWatchListDefinitions.TUPLE_RANKING_WATCH_LIST_DERIVATE_SCORE[self._index_tuple.DATA_CONTENT][0])

        self._str_ranking_watch_list_fundamentals_score_column_name = (
            myRankingWatchListDefinitions.TUPLE_RANKING_WATCH_LIST_FUNDAMENTALS_SCORE[self._index_tuple.DATA_CONTENT][0])

        self._str_ranking_watch_list_performance_score_column_name = (
            myRankingWatchListDefinitions.TUPLE_RANKING_WATCH_LIST_PERFORMANCE_SCORE[self._index_tuple.DATA_CONTENT][0])

        self._str_ranking_watch_list_overall_score_column_name = (
            myRankingWatchListDefinitions.TUPLE_RANKING_WATCH_LIST_OVERALL_SCORE[self._index_tuple.DATA_CONTENT][0])

    # Write refreshed score histories
    def _update_score_values(
        self,
        str_ranking_data_base_file_name: str,
        ranking_table_name: str,
        str_target_array_col: str,
        str_source_score_col: str,
    ) -> None:
        """Generic method to update a score column from the ranking database.

        Attaches the ranking database, upserts the score values into the target
        column, and limits the JSON array to *DATA_BASE_INT_NUMBER_PRECEDED_DATA*
        elements.  The ranking database is always detached in the ``finally`` block.
        """

        str_target_quote_isin = self._str_scores_time_series_quote_isin_column_name
        str_source_quote_isin = self._str_ranking_watch_list_quote_isin_column_name
        num_array_fields = myScoresTimeSeriesDefinitions.DATA_BASE_INT_NUMBER_PRECEDED_DATA

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(
                    f'ATTACH DATABASE "{str_ranking_data_base_file_name}" AS db_ranking'
                )

                sql_update = f"""
                    INSERT INTO {self._str_sql_schema}.{self._str_table_name} (
                        {str_target_quote_isin},
                        {str_target_array_col}
                    )
                    SELECT
                        src.{str_source_quote_isin},
                        json_array(src.{str_source_score_col})
                    FROM db_ranking.{ranking_table_name} AS src
                    WHERE src.{str_source_score_col} IS NOT NULL
                    ON CONFLICT({str_target_quote_isin}) DO UPDATE SET
                        {str_target_array_col} = (
                            SELECT json_group_array(value)
                            FROM (
                                SELECT json_extract(excluded.{str_target_array_col}, '$[0]') AS value
                                UNION ALL
                                SELECT value
                                FROM json_each(
                                    ifnull({self._str_sql_schema}.{self._str_table_name}.{str_target_array_col}, '[]')
                                )
                                LIMIT {num_array_fields}
                            )
                        )
                """

                self._my_sql_cursor.execute(sql_update)
                self._my_sql_connection.commit()

            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s",
                    self._update_score_values.__name__, err
                )
                raise
            finally:
                try:
                    self._my_sql_cursor.execute('DETACH DATABASE db_ranking')
                    self._my_sql_connection.commit()
                except sqlite3.OperationalError:
                    pass

    # -- Public convenience wrappers -----------------------------------------

    def update_analyst_score_values(
        self, str_ranking_data_base_file_name: str, ranking_table_name: str
    ) -> None:
        """Update analyst scores from the ranking database."""
        self._update_score_values(
            str_ranking_data_base_file_name,
            ranking_table_name,
            self._str_scores_time_series_analyst_score_column_name,
            self._str_ranking_watch_list_analyst_score_column_name,
        )

    def update_derivate_score_values(
        self, str_ranking_data_base_file_name: str, ranking_table_name: str
    ) -> None:
        """Update derivative scores from the ranking database."""
        self._update_score_values(
            str_ranking_data_base_file_name,
            ranking_table_name,
            self._str_scores_time_series_derivate_score_column_name,
            self._str_ranking_watch_list_derivate_score_column_name,
        )

    def update_fundamental_score_values(
        self, str_ranking_data_base_file_name: str, ranking_table_name: str
    ) -> None:
        """Update fundamental scores from the ranking database."""
        self._update_score_values(
            str_ranking_data_base_file_name,
            ranking_table_name,
            self._str_scores_time_series_fundamentals_score_column_name,
            self._str_ranking_watch_list_fundamentals_score_column_name,
        )

    def update_performance_score_values(
        self, str_ranking_data_base_file_name: str, ranking_table_name: str
    ) -> None:
        """Update performance scores from the ranking database."""
        self._update_score_values(
            str_ranking_data_base_file_name,
            ranking_table_name,
            self._str_scores_time_series_performance_score_column_name,
            self._str_ranking_watch_list_performance_score_column_name,
        )

    def update_overall_score_values(
        self, str_ranking_data_base_file_name: str, ranking_table_name: str
    ) -> None:
        """Update overall scores from the ranking database."""
        self._update_score_values(
            str_ranking_data_base_file_name,
            ranking_table_name,
            self._str_scores_time_series_overall_score_column_name,
            self._str_ranking_watch_list_overall_score_column_name,
        )

    # Persist fitted trend results
    def update_analyst_score_evaluations(self, dict_evaluations: dict[str, dict]) -> None:
        """Store each analyst-score fit as JSON in its ISIN's evaluation column."""
        str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {self._str_scores_time_series_analyst_score_eval_column_name} = ? '
            f'WHERE {self._str_scores_time_series_quote_isin_column_name} = ?'
        )

        if self._my_sql_connection and self._my_sql_cursor and dict_evaluations:
            try:
                list_updates = [
                    (json.dumps(dict_evaluation, ensure_ascii=False), str_isin)
                    for str_isin, dict_evaluation in dict_evaluations.items()
                ]
                self._my_sql_cursor.executemany(str_text, list_updates)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_analyst_score_evaluations.__name__, err, str_text
                )
                raise

    def update_derivate_score_evaluations(self, dict_evaluations: dict[str, dict]) -> None:
        """Store each derivative-score fit as JSON in its ISIN's evaluation column."""
        str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {self._str_scores_time_series_derivate_score_eval_column_name} = ? '
            f'WHERE {self._str_scores_time_series_quote_isin_column_name} = ?'
        )

        if self._my_sql_connection and self._my_sql_cursor and dict_evaluations:
            try:
                list_updates = [
                    (json.dumps(dict_evaluation, ensure_ascii=False), str_isin)
                    for str_isin, dict_evaluation in dict_evaluations.items()
                ]
                self._my_sql_cursor.executemany(str_text, list_updates)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_derivate_score_evaluations.__name__, err, str_text
                )
                raise

    def update_fundamental_score_evaluations(self, dict_evaluations: dict[str, dict]) -> None:
        """Store each fundamental-score fit as JSON in its ISIN's evaluation column."""
        str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {self._str_scores_time_series_fundamentals_score_eval_column_name} = ? '
            f'WHERE {self._str_scores_time_series_quote_isin_column_name} = ?'
        )

        if self._my_sql_connection and self._my_sql_cursor and dict_evaluations:
            try:
                list_updates = [
                    (json.dumps(dict_evaluation, ensure_ascii=False), str_isin)
                    for str_isin, dict_evaluation in dict_evaluations.items()
                ]
                self._my_sql_cursor.executemany(str_text, list_updates)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_fundamental_score_evaluations.__name__, err, str_text
                )
                raise

    def update_performance_score_evaluations(self, dict_evaluations: dict[str, dict]) -> None:
        """Store each performance-score fit as JSON in its ISIN's evaluation column."""
        str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {self._str_scores_time_series_performance_score_eval_column_name} = ? '
            f'WHERE {self._str_scores_time_series_quote_isin_column_name} = ?'
        )

        if self._my_sql_connection and self._my_sql_cursor and dict_evaluations:
            try:
                list_updates = [
                    (json.dumps(dict_evaluation, ensure_ascii=False), str_isin)
                    for str_isin, dict_evaluation in dict_evaluations.items()
                ]
                self._my_sql_cursor.executemany(str_text, list_updates)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_performance_score_evaluations.__name__, err, str_text
                )
                raise

    def update_overall_score_evaluations(self, dict_evaluations: dict[str, dict]) -> None:
        """Store each overall-score fit as JSON in its ISIN's evaluation column."""
        str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {self._str_scores_time_series_overall_score_eval_column_name} = ? '
            f'WHERE {self._str_scores_time_series_quote_isin_column_name} = ?'
        )

        if self._my_sql_connection and self._my_sql_cursor and dict_evaluations:
            try:
                list_updates = [
                    (json.dumps(dict_evaluation, ensure_ascii=False), str_isin)
                    for str_isin, dict_evaluation in dict_evaluations.items()
                ]
                self._my_sql_cursor.executemany(str_text, list_updates)
                self._my_sql_connection.commit()
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.update_overall_score_evaluations.__name__, err, str_text
                )
                raise

    # Read score histories
    def get_score_lists_per_isin(self, str_isin: str) -> dict[str, list]:
        """Return score histories keyed by their column names for one ISIN."""

        str_quote_isin = self._str_scores_time_series_quote_isin_column_name
        str_analyst_array_col = self._str_scores_time_series_analyst_score_column_name
        str_derivate_array_col = self._str_scores_time_series_derivate_score_column_name
        str_fundamentals_array_col = self._str_scores_time_series_fundamentals_score_column_name
        str_performance_array_col = self._str_scores_time_series_performance_score_column_name
        str_overall_array_col = self._str_scores_time_series_overall_score_column_name

        str_text = (
            f'SELECT {str_analyst_array_col}, {str_derivate_array_col}, {str_fundamentals_array_col}, '
            f'{str_performance_array_col}, {str_overall_array_col} '
            f'FROM {self._str_sql_schema}.{self._str_table_name} WHERE {str_quote_isin} = ?'
        )

        list_score_columns = [
            str_analyst_array_col,
            str_derivate_array_col,
            str_fundamentals_array_col,
            str_performance_array_col,
            str_overall_array_col,
        ]
        result: dict[str, list] = {str_column: [] for str_column in list_score_columns}

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(str_text, (str_isin,))

                list_result = self._my_sql_cursor.fetchone()

                if list_result is None:
                    return result

                for str_column, list_scores in zip(list_score_columns, list_result):
                    try:
                        if isinstance(list_scores, str):
                            list_scores = literal_eval(list_scores)
                        if not isinstance(list_scores, (list, tuple)):
                            list_scores = []
                    except (SyntaxError, ValueError):
                        list_scores = []
                    result[str_column] = list(list_scores)

            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.get_score_lists_per_isin.__name__, err, str_text
                )
                raise
        return result

    def _get_score_series(self, str_score_column_name: str) -> dict[str, list]:
        """Return parsed score arrays from one column keyed by ISIN.

        The arrays preserve their stored order (newest observation first),
        which the trend fitter reverses before interpreting chronological
        direction. Text values are parsed as Python literals; malformed
        values and values that do not contain a list or tuple become empty
        histories so the analysis can report insufficient data for that ISIN.
        """
        str_text = (
            f'SELECT {self._str_scores_time_series_quote_isin_column_name}, '
            f'{str_score_column_name} '
            f'FROM {self._str_sql_schema}.{self._str_table_name}'
        )
        result: dict[str, list] = {}

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(str_text)
                for str_isin, list_scores in self._my_sql_cursor.fetchall():
                    try:
                        if isinstance(list_scores, str):
                            list_scores = literal_eval(list_scores)
                        if not isinstance(list_scores, (list, tuple)):
                            list_scores = []
                    except (SyntaxError, ValueError):
                        list_scores = []
                    result[str_isin] = list(list_scores)
            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self._get_score_series.__name__, err, str_text
                )
                raise

        return result

    def get_analyst_score_series(self) -> dict[str, list]:
        """Return analyst-score histories keyed by ISIN."""
        return self._get_score_series(self._str_scores_time_series_analyst_score_column_name)

    def get_derivate_score_series(self) -> dict[str, list]:
        """Return derivative-score histories keyed by ISIN."""
        return self._get_score_series(self._str_scores_time_series_derivate_score_column_name)

    def get_fundamental_score_series(self) -> dict[str, list]:
        """Return fundamental-score histories keyed by ISIN."""
        return self._get_score_series(self._str_scores_time_series_fundamentals_score_column_name)

    def get_performance_score_series(self) -> dict[str, list]:
        """Return performance-score histories keyed by ISIN."""
        return self._get_score_series(self._str_scores_time_series_performance_score_column_name)

    def get_overall_score_series(self) -> dict[str, list]:
        """Return overall-score histories keyed by ISIN."""
        return self._get_score_series(self._str_scores_time_series_overall_score_column_name)
