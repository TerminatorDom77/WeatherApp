import pytest
from model.services import WeatherFetcher, DataProcessor, WeatherRowIterator
from pyspark.testing import assertDataFrameEqual
import pandas as pd
import csv

@pytest.fixture
def fetcher():
    return WeatherFetcher()

@pytest.fixture
def test_data(spark):
    data = [(1,4), (2,5), (3,6)]
    return spark.createDataFrame(data=data, schema="col1 int, col2 int")

def test_fetch_all_data(fetcher, tmp_path, test_data, spark):
    """Tests to see if a csv file can be read and returned as a pandas dataframe"""
    data = [["col1", "col2"], [1, 4], [2, 5], [3, 6]]
    csv_file = tmp_path / "test.csv"
    with open(csv_file, "w", encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerows(data)

    actual_data = fetcher.fetch_all_data(str(csv_file), spark)
    assertDataFrameEqual(actual_data, test_data)

def test_fetch_column(fetcher, test_data):
    actual_column = fetcher.fetch_column(test_data, "col1")
    expected_column = test_data.select("col1")
    assertDataFrameEqual(actual_column, expected_column)

def test_fetch_rows(fetcher, test_data):
    rows = fetcher.fetch_column_data(test_data.select("col1"))
    next(rows)
    assert next(rows) == 2

def test_weather_iterator(test_data):
    processor = DataProcessor()
    data_rows = processor.normalize_data(test_data)
    data_rows_iter = WeatherRowIterator(data_rows)
    next(data_rows_iter)
    next(data_rows_iter)
    assert next(data_rows_iter) == {"col1": 3, "col2": 6}
