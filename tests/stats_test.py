from model.stats import stats
from pandas.testing import assert_series_equal
import pandas as pd
import pytest

@pytest.fixture
def test_data(spark):
    data = [4, 19, 18, 35, 28, 12, 24, 19, 54, 45, 28, 19, 13]
    df = spark.createDataFrame([(value,) for value in data], schema = "col1 int")
    return df.pandas_api()["col1"]

def test_mean(test_data):
    assert round(stats.mean(test_data), 2) == 24.46

def test_median(test_data):
    assert round(stats.median(test_data), 2) == 19

def test_mode(test_data):
    assert stats.mode(test_data) == 19

def test_std(test_data):
    assert round(stats.std(test_data), 2) == 13.75

def test_data_range(test_data):
    assert stats.data_range(test_data) == 50

def test_skew(test_data):
    assert round(stats.skew(test_data), 2) == 0.87

def test_summary(test_data):
    expected_summary = pd.Series(
        [13.00, 24.46, 13.75, 4.00, 18.00, 19.00, 28.00, 54.00, 0.87,],
        index=["count", "mean", "std", "min", "25%", "50%", "75%", "max", "skew"],
        name="col1", dtype="float64")
    assert_series_equal(stats.summary(test_data).round(2), expected_summary)

def test_find_outliers(spark):
    values = [48, 52, 47, 55, 51, 49, 53, 46, 50, 54, 48,
57, 52, 49, 51, 56, 47, 53, 50, 45, 150, -20]
    df = spark.createDataFrame([(value,) for value in values], schema = "col1 int")
    col = df.pandas_api()["col1"]
    assert stats.find_outliers(col) == [150, -20]