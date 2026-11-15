"""Entry point for quick testing of the myTimeSeries package."""

from mytimeseries import MyTimeSeries


def main() -> None:
    """Demonstrate basic usage of the MyTimeSeries class."""
    my_time_series = MyTimeSeries(
        '/Users/oliverrudow/PycharmProjects/Data',
        'time_series_data_base.db',
    )
    my_time_series.update_scores()
    print(my_time_series.get_sector_table())
    my_time_series.close_time_series()


if __name__ == '__main__':
    main()
