# myTimeSeries

The **myTimeSeries** package stores SQLite tables for various time-series data. It tracks percentage changes
for sectors and industries over time, alongside dedicated time series for analyst, derivative,
fundamental, performance, and overall score values.

## Installation

Install the package via `pip`:

```bash
pip install mytimeseries
```

## Project Structure

The package is organised into three parallel domains (sectors, industries, scores), each with a
definitions module, a high-level time-series class, and a low-level SQL-table class. An additional
update-manager controls daily update permissions.

```
mytimeseries/
├── __init__.py                          # Package entry point with __all__
├── myTimeSeries.py                      # Main orchestrator class
├── mySectorsTimeSeries.py               # High-level API for sectors
├── mySectorsTimeSeriesDefinitions.py    # Constants & column definitions
├── myTableSQLSectorsTimeSeries.py       # SQL operations for sectors
├── myIndustriesTimeSeries.py            # High-level API for industries
├── myIndustriesTimeSeriesDefinitions.py # Constants & column definitions
├── myTableSQLIndustriesTimeSeries.py    # SQL operations for industries
├── myScoresTimeSeries.py                # High-level API for scores
├── myScoresTimeSeriesDefinitions.py     # Constants & column definitions
├── myTableSQLScoresTimeSeries.py        # SQL operations for scores
├── myTableSQLUpdateManager.py           # Controls daily update permissions
└── myUpdateManagerDefinitions.py        # Constants for update manager
```

## Usage

```python
from mytimeseries import MyTimeSeries

my_time_series = MyTimeSeries('/path/to/data', 'time_series_data_base.db')
my_time_series.update_scores()
print(my_time_series.get_sector_table())
my_time_series.close_time_series()
```

## Configuration

The following environment variables can be used to override default paths:

| Variable          | Default                                      | Description              |
|-------------------|----------------------------------------------|--------------------------|
| `SAFETY_COPY_DIR` | `~/Library/Mobile Documents/.../Data`        | Directory for safety copies |
| `RANKING_DATA_BASE` | `/Users/oliverrudow/PycharmProjects/Data/shares_data_base.db` | Path to the ranking database |

## Contributing

Open issues or submit pull requests on the project repository.

## License

© 2026, Brain Center Höfen. All rights reserved.
**Author:** Oliver Rudow (<oliver.rudow@googlemail.com>)
**Version:** 0.3.0