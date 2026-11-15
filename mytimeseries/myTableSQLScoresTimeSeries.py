"""SQL operations for the scores time-series SQLite table."""

import dataclasses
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

    # Source column names
    _str_ranking_watch_list_quote_isin_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_analyst_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_derivate_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_fundamentals_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_performance_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_ranking_watch_list_overall_score_column_name: str = dataclasses.field(repr=False, default='')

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

        # column derivate score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column fundamentals score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column performance score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column overall score
        my_special_tuple = myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE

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

    def _init_table_columns(self) -> None:

        self._str_scores_time_series_quote_isin_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN)

        self._int_scores_time_series_quote_isin_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN)

        self._str_scores_time_series_analyst_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE)

        self._int_scores_time_series_analyst_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE)

        self._str_scores_time_series_derivate_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE)

        self._int_scores_time_series_derivate_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE)

        self._str_scores_time_series_fundamentals_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE)

        self._int_scores_time_series_fundamentals_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE)

        self._str_scores_time_series_performance_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE)

        self._int_scores_time_series_performance_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE)

        self._str_scores_time_series_overall_score_column_name = self.get_column_name_from_dict(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE)

        self._int_scores_time_series_overall_score_column_index = self.get_column_index_from_list(
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE)

    def _init_source_columns(self) -> None:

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

    def get_score_lists_per_isin(self, str_isin: str) -> list[list]:
        """Return all score arrays for a given ISIN, parsed from JSON strings."""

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

        result: list[list] = []

        if self._my_sql_connection and self._my_sql_cursor:
            try:
                self._my_sql_cursor.execute(str_text, (str_isin,))
                list_result = self._my_sql_cursor.fetchone()

                if list_result is None:
                    return []

                for elem in list_result:
                    if isinstance(elem, str):
                        result.append(literal_eval(elem))
                    else:
                        result.append(elem)

            except sqlite3.OperationalError as err:
                _logger.error(
                    "Operational error in %s: %s — SQL: %s",
                    self.get_score_lists_per_isin.__name__, err, str_text
                )
                raise

        return result
