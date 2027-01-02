"""SQL operations for the scores time-series SQLite table."""

__title__: str = "myTableSQLDifferentialRankingWatchList"
__version__: str = "0.1.0"
__author__: str = "Oliver Rudow"
__copyright__: str = "Copyright 2026, Brain Center Höfen"

import dataclasses
import sqlite3
import logging

from mydatabase import myTableSQL
from mytimeseries import myScoresTimeSeriesDefinitions
from mysharesdefinition import myDifferentialRankingWatchListDefinitions

_logger: logging.Logger = logging.getLogger(__name__)


@dataclasses.dataclass(init=False)
class MyTableSQLDifferentialRankingWatchList(myTableSQL.MyTableSQL):
    """Manages SQL operations for the scores time-series table in SQLite."""

    _str_static_watch_list_name: str = dataclasses.field(repr=False, default='')

    _dict_table_settings: dict[str, tuple] = dataclasses.field(repr=False, default=dict[str, tuple])

    # Column indices
    _int_differential_ranking_watch_list_quote_isin_column_index: int = dataclasses.field(repr=False, default=0)
    _int_differential_ranking_watch_list_analyst_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_differential_ranking_watch_list_derivate_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_differential_ranking_watch_list_fundamentals_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_differential_ranking_watch_list_performance_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_differential_ranking_watch_list_overall_score_column_index: int = dataclasses.field(repr=False, default=0)
    _int_differential_ranking_watch_list_overall_score_recalc_column_index: int = dataclasses.field(repr=False, default=0)

    # Column names
    _str_differential_ranking_watch_list_quote_isin_column_name: str = dataclasses.field(repr=False, default='')
    _str_differential_ranking_watch_list_analyst_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_differential_ranking_watch_list_derivate_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_differential_ranking_watch_list_fundamentals_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_differential_ranking_watch_list_performance_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_differential_ranking_watch_list_overall_score_column_name: str = dataclasses.field(repr=False, default='')
    _str_differential_ranking_watch_list_overall_score_recalc_column_name: str = dataclasses.field(repr=False, default='')

    # Source column names
    _str_source_time_series_table_name: str = dataclasses.field(repr=False, default="")
    _str_source_time_series_schema_name: str = dataclasses.field(repr=False, default="")

    _str_scores_time_series_quote_isin_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_analyst_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_derivate_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_fundamentals_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_performance_score_eval_column_name: str = dataclasses.field(repr=False, default='')
    _str_scores_time_series_overall_score_eval_column_name: str = dataclasses.field(repr=False, default='')

    # score table
    _str_score_table_name: str = dataclasses.field(repr=False, default='')
    _str_score_table_weight_column_name: str = dataclasses.field(repr=False, default='')
    _str_score_table_weight_name_column_name: str = dataclasses.field(repr=False, default='')

    # Table setup and compatibility migration
    def __init__(self, the_sql_connection: sqlite3.Connection,
                 the_sql_cursor: sqlite3.Cursor) -> None:
        super().__init__(the_sql_connection, the_sql_cursor)

        self._dict_table_settings = {}

        # SQL Data Base Scheme
        self.set_sql_data_base_schema(myDifferentialRankingWatchListDefinitions.STR_DATA_BASE_SCHEMA_NAME)

        # SQL Table Name
        self.set_table_name(myDifferentialRankingWatchListDefinitions.STR_DATA_BASE_TABLE_NAME)

        # column quote isin
        my_special_tuple = myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_QUOTE_ISIN

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column analyst score
        my_special_tuple = myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_ANALYST_SCORE

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column derivate score
        my_special_tuple = myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_DERIVATE_SCORE

        self._dict_table_settings[my_special_tuple[self._index_tuple.OPTION_NAME]] = (
            my_special_tuple)[self._index_tuple.DATA_CONTENT]

        # column fundamentals score
        my_special_tuple = myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_FUNDAMENTALS_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column performance score
        my_special_tuple = myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_PERFORMANCE_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column overall score
        my_special_tuple = myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_OVERALL_SCORE

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # column overall score
        my_special_tuple = myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_OVERALL_SCORE_RECALC

        self._dict_table_settings.update(
            {my_special_tuple[self._index_tuple.OPTION_NAME]: my_special_tuple[
                self._index_tuple.DATA_CONTENT]})

        # SQL Data Base Column Settings
        self.set_dict_table_settings(self._dict_table_settings)

        self._init_table_columns()

        self._init_source_columns()

        self._init_score_table()

        if not self.check_sql_data_base_table_exists():
            self.create_sql_data_base_table()

        self._update_differential_ranking_watch_list_quote_isin()

    def _init_table_columns(self) -> None:

        self._str_differential_ranking_watch_list_quote_isin_column_name = self.get_column_name_from_dict(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_QUOTE_ISIN)

        self._int_differential_ranking_watch_list_quote_isin_column_index = self.get_column_index_from_list(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_QUOTE_ISIN)

        self._str_differential_ranking_watch_list_analyst_score_column_name = self.get_column_name_from_dict(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_ANALYST_SCORE)

        self._int_differential_ranking_watch_list_analyst_score_column_index = self.get_column_index_from_list(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_ANALYST_SCORE)

        self._str_differential_ranking_watch_list_derivate_score_column_name = self.get_column_name_from_dict(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_DERIVATE_SCORE)

        self._int_differential_ranking_watch_list_derivate_score_column_index = self.get_column_index_from_list(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_DERIVATE_SCORE)

        self._str_differential_ranking_watch_list_fundamentals_score_column_name = self.get_column_name_from_dict(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_FUNDAMENTALS_SCORE)

        self._int_differential_ranking_watch_list_fundamentals_score_column_index = self.get_column_index_from_list(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_FUNDAMENTALS_SCORE)

        self._str_differential_ranking_watch_list_performance_score_column_name = self.get_column_name_from_dict(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_PERFORMANCE_SCORE)

        self._int_differential_ranking_watch_list_performance_score_column_index = self.get_column_index_from_list(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_PERFORMANCE_SCORE)

        self._str_differential_ranking_watch_list_overall_score_column_name = self.get_column_name_from_dict(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_OVERALL_SCORE)

        self._int_differential_ranking_watch_list_overall_score_column_index = self.get_column_index_from_list(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_OVERALL_SCORE)

        self._str_differential_ranking_watch_list_overall_score_recalc_column_name = self.get_column_name_from_dict(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_OVERALL_SCORE_RECALC)

        self._int_differential_ranking_watch_list_overall_score_recalc_column_index = self.get_column_index_from_list(
            myDifferentialRankingWatchListDefinitions.TUPLE_DIFFERENTIAL_RANKING_WATCH_LIST_OVERALL_SCORE_RECALC)

    def _init_source_columns(self) -> None:
        """Resolve source score columns in the ranking database."""
        self._str_source_time_series_table_name = myScoresTimeSeriesDefinitions.STR_DATA_BASE_TABLE_NAME

        self._str_source_time_series_schema_name = myScoresTimeSeriesDefinitions.STR_DATA_BASE_SCHEMA_NAME

        self._str_scores_time_series_quote_isin_column_name = (
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_QUOTE_ISIN[self._index_tuple.DATA_CONTENT][0])

        self._str_scores_time_series_analyst_score_eval_column_name = (
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_ANALYST_SCORE_EVAL[self._index_tuple.DATA_CONTENT][0])

        self._str_scores_time_series_derivate_score_eval_column_name = (
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_DERIVATE_SCORE_EVAL[self._index_tuple.DATA_CONTENT][
                0])

        self._str_scores_time_series_fundamentals_score_eval_column_name = (
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_FUNDAMENTALS_SCORE_EVAL[self._index_tuple.DATA_CONTENT][
                0])

        self._str_scores_time_series_performance_score_eval_column_name = (
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_PERFORMANCE_SCORE_EVAL[
                self._index_tuple.DATA_CONTENT][
                0])

        self._str_scores_time_series_overall_score_eval_column_name = (
            myScoresTimeSeriesDefinitions.TUPLE_SCORES_TIME_SERIES_OVERALL_SCORE_EVAL[
                self._index_tuple.DATA_CONTENT][
                0])

    def _init_score_table(self):
        self._str_score_table_name = myDifferentialRankingWatchListDefinitions.STR_SCORE_TABLE_NAME

        self._str_score_table_weight_name_column_name = (
            myDifferentialRankingWatchListDefinitions.TUPLE_SCORE_TABLE_WEIGHT_NAME)[
            self._index_tuple.DATA_CONTENT][0]

        self._str_score_table_weight_column_name = (
            myDifferentialRankingWatchListDefinitions.TUPLE_SCORE_TABLE_WEIGHT)[
            self._index_tuple.DATA_CONTENT][0]

    def _set_score_table(self, list_score_table_data: list[tuple]) -> None:

        self.drop_sql_table(self._str_score_table_name)

        _first_column = ()

        _first_column = myDifferentialRankingWatchListDefinitions.TUPLE_SCORE_TABLE_WEIGHT_NAME[
                self._index_tuple.DATA_CONTENT]

        _second_column = ()

        _second_column = myDifferentialRankingWatchListDefinitions.TUPLE_SCORE_TABLE_WEIGHT[
                self._index_tuple.DATA_CONTENT]


        my_list: list = [' '.join(_first_column), ' '.join(_second_column)]

        str_table_definition = ', '.join(my_list)

        str_text = (f'CREATE TABLE IF NOT EXISTS {self._str_score_table_name} '
                    f'({str_table_definition})')

        str_text_insert = f'INSERT INTO {self._str_score_table_name} VALUES (?, ?) '

        try:

            self._my_sql_cursor.execute(str_text)

            self._my_sql_cursor.executemany(str_text_insert, list_score_table_data)

            self._my_sql_connection.commit()

        except sqlite3.OperationalError as err:

            print(f'---- Operational Error in {__title__}, {self._set_score_table.__name__} ----, \n'
                  f'---- the Text {str_text} has caused an Error {err} ! ----')

            exit(1)

    def _update_differential_ranking_watch_list_quote_isin(self) -> None:
        """Insert source ISINs without changing existing score values."""
        str_text = (
            f'INSERT OR IGNORE INTO {self._str_sql_schema}.{self._str_table_name} '
            f'({self._str_differential_ranking_watch_list_quote_isin_column_name}) '
            f'SELECT {self._str_scores_time_series_quote_isin_column_name} '
            f'FROM {self._str_source_time_series_schema_name}.'
            f'{self._str_source_time_series_table_name} '
        )

        self._execute_differential_ranking_update(
            str_text,
            self._update_differential_ranking_watch_list_quote_isin.__name__,
        )

    def update_differential_ranking_watch_list_analyst_score(self) -> None:
        """Update only analyst scores for ISINs already in the watch list."""
        self._update_differential_ranking_watch_list_score(
            self._str_scores_time_series_analyst_score_eval_column_name,
            self._str_differential_ranking_watch_list_analyst_score_column_name,
        )

    def update_differential_ranking_watch_list_derivate_score(self) -> None:
        """Update only analyst scores for ISINs already in the watch list."""
        self._update_differential_ranking_watch_list_score(
            self._str_scores_time_series_derivate_score_eval_column_name,
            self._str_differential_ranking_watch_list_derivate_score_column_name,
        )

    def update_differential_ranking_watch_list_fundamentals_score(self) -> None:
        """Update only analyst scores for ISINs already in the watch list."""
        self._update_differential_ranking_watch_list_score(
            self._str_scores_time_series_fundamentals_score_eval_column_name,
            self._str_differential_ranking_watch_list_fundamentals_score_column_name,
        )

    def update_differential_ranking_watch_list_performance_score(self) -> None:
        """Update only analyst scores for ISINs already in the watch list."""
        self._update_differential_ranking_watch_list_score(
            self._str_scores_time_series_performance_score_eval_column_name,
            self._str_differential_ranking_watch_list_performance_score_column_name,
        )

    def update_differential_ranking_watch_list_overall_score(self) -> None:
        """Update only analyst scores for ISINs already in the watch list."""
        self._update_differential_ranking_watch_list_score(
            self._str_scores_time_series_overall_score_eval_column_name,
            self._str_differential_ranking_watch_list_overall_score_column_name,
        )

    def _update_differential_ranking_watch_list_score(
            self, str_source_score_eval_column_name: str,
            str_target_score_column_name: str) -> None:
        """Update an existing score column from its source evaluation JSON."""
        str_text = (
            f'UPDATE {self._str_sql_schema}.{self._str_table_name} '
            f'SET {str_target_score_column_name} = COALESCE('
            f"json_extract((SELECT {str_source_score_eval_column_name} "
            f'FROM {self._str_source_time_series_schema_name}.'
            f'{self._str_source_time_series_table_name} '
            f'WHERE {self._str_scores_time_series_quote_isin_column_name} = '
            f'{self._str_sql_schema}.{self._str_table_name}.'
            f'{self._str_differential_ranking_watch_list_quote_isin_column_name}), '
            f"'$.score'), "
            f"json_extract((SELECT {str_source_score_eval_column_name} "
            f'FROM {self._str_source_time_series_schema_name}.'
            f'{self._str_source_time_series_table_name} '
            f'WHERE {self._str_scores_time_series_quote_isin_column_name} = '
            f'{self._str_sql_schema}.{self._str_table_name}.'
            f'{self._str_differential_ranking_watch_list_quote_isin_column_name}), '
            f"'$.score_value')) "
            f'WHERE {self._str_differential_ranking_watch_list_quote_isin_column_name} '
            f'IN (SELECT {self._str_scores_time_series_quote_isin_column_name} '
            f'FROM {self._str_source_time_series_schema_name}.'
            f'{self._str_source_time_series_table_name})'
        )

        self._execute_differential_ranking_update(
            str_text,
            self._update_differential_ranking_watch_list_score.__name__,
        )

    def recalculate_differential_ranking_watch_list_overall_score(self) -> None:

        # generate score table
        self._set_score_table(myDifferentialRankingWatchListDefinitions.LIST_WEIGHT_SCORE_TABLE)

        _score = self._str_score_table_name

        _score_first_col = myDifferentialRankingWatchListDefinitions.TUPLE_SCORE_TABLE_WEIGHT_NAME[
            self._index_tuple.DATA_CONTENT][0]

        _score_second_col = myDifferentialRankingWatchListDefinitions.TUPLE_SCORE_TABLE_WEIGHT[
            self._index_tuple.DATA_CONTENT][0]

        _table = self._str_table_name

        _result = self._str_differential_ranking_watch_list_overall_score_recalc_column_name

        value_1 = self._str_differential_ranking_watch_list_analyst_score_column_name

        value_2 = self._str_differential_ranking_watch_list_derivate_score_column_name

        value_3 = self._str_differential_ranking_watch_list_fundamentals_score_column_name

        value_4 = self._str_differential_ranking_watch_list_performance_score_column_name

        str_text = (f'UPDATE {_table} '
                    f'SET {_result} = ROUND(CAST('
                    f'('
                    f'COALESCE({value_1} * s.w_1, 0) + '
                    f'COALESCE({value_2} * s.w_2, 0) + '
                    f'COALESCE({value_3} * s.w_3, 0) + '
                    f'COALESCE({value_4} * s.w_4, 0)) AS REAL '
                    f') '
                    f'/ '
                    f'CAST('
                    f'(CASE WHEN {value_1} IS NOT NULL THEN s.w_1 ELSE 0 END) + '
                    f'(CASE WHEN {value_2} IS NOT NULL THEN s.w_2 ELSE 0 END) + '
                    f'(CASE WHEN {value_3} IS NOT NULL THEN s.w_3 ELSE 0 END) + '
                    f'(CASE WHEN {value_4} IS NOT NULL THEN s.w_4 ELSE 0 END) '
                    f'AS REAL), 1) '
                    f'FROM '
                    f'( '
                    f'SELECT '
                    f'( SELECT {_score_second_col} FROM {_score} WHERE {_score_first_col} = \'weight_1\' ) AS w_1, '
                    f'( SELECT {_score_second_col} FROM {_score} WHERE {_score_first_col} = \'weight_2\' ) AS w_2, '
                    f'( SELECT {_score_second_col} FROM {_score} WHERE {_score_first_col} = \'weight_3\' ) AS w_3, '
                    f'( SELECT {_score_second_col} FROM {_score} WHERE {_score_first_col} = \'weight_4\' ) AS w_4 '
                    f') '
                    f'AS s '
                    f'WHERE ('
                    f'{value_1} IS NOT NULL OR '
                    f'{value_2} IS NOT NULL OR '
                    f'{value_3} IS NOT NULL OR '
                    f'{value_4} IS NOT NULL '
                    f')')

        self._execute_differential_ranking_update(
            str_text,
            self.recalculate_differential_ranking_watch_list_overall_score.__name__,
        )

    def _execute_differential_ranking_update(self, str_text: str, str_method_name: str) -> None:
        try:
            self._my_sql_cursor.execute(str_text)
            self._my_sql_connection.commit()
        except sqlite3.OperationalError as err:
            print(f'---- Operational Error in {__title__}, {str_method_name} ----, \n'
                  f'---- the Text {str_text} has caused an Error {err} ! ----')
            exit(1)


