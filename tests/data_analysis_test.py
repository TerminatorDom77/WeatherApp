import pytest
from model.data_analysis import *
from pandas.testing import assert_series_equal
import pandas as pd
from pyspark.testing import assertDataFrameEqual

@pytest.fixture
def test_data(spark):
    data = [
        (12, "Perth"), (33, "Sydney"), (8, "Canberra"), (18, "Perth"),
        (14, "Sydney"), (22, "Canberra"), (21, "Perth"), (27, "Sydney"),
        (33, "Canberra"), (25, "Perth"), (19, "Sydney"), (16, "Canberra"),
        (9, "Perth"),]
    return spark.createDataFrame(data, schema = "col1 int, Location string")

def test_filter_by_city(test_data, spark):
    expected_data = spark.createDataFrame([(12, "Perth"), (18, "Perth"),
            (21, "Perth"), (25, "Perth"), (9, "Perth"),],
            schema = test_data.schema)
    actual_data = filter_column(test_data, 'Location', 'Perth', '=', 'Perth')
    assertDataFrameEqual(actual_data, expected_data)

def test_filter_column_greater_than_city(test_data, spark):
    expected = spark.createDataFrame([(18, "Perth"), (21, "Perth"), (25, "Perth")],
                                     schema=test_data.schema)
    actual = filter_column(test_data, "col1", 15, ">", "Perth")
    assertDataFrameEqual(actual, expected)

def test_filter_column_less_than_city(test_data, spark):
    expected = spark.createDataFrame([(12, "Perth"), (9, "Perth")],
                                     schema=test_data.schema)
    actual = filter_column(test_data, "col1", 15, "<", "Perth")
    assertDataFrameEqual(actual, expected)