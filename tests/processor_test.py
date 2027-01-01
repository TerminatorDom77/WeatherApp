import pytest
from model.services import DataProcessor
import pandas as pd

@pytest.fixture
def test_data(spark):
    data = [(1,3), (2,4)]
    return spark.createDataFrame(data=data, schema="col1 int, col2 int")

@pytest.fixture
def processor():
    return DataProcessor()

def test_normalize_data(processor, test_data):
    """Tests to see if a pandas dataframe can be converted into a list of dictionaries"""
    actual = processor.normalize_data(test_data)
    expected = [{"col1": 1, "col2": 3}, {"col1": 2, "col2": 4}]
    assert actual == expected

def test_convert_temp1():
    assert round(DataProcessor.convert_temp(88, "f"), 2) == 31.11

def test_convert_temp2():
    assert round(DataProcessor.convert_temp(16, "c"), 2) == 60.8

def test_convert_speed1():
    assert round(DataProcessor.convert_wind_speed(13, "km"), 2) == 8.08

def test_convert_speed2():
    assert round(DataProcessor.convert_wind_speed(4, "mi"), 2) == 6.44

def test_categorize_temp(spark):
    data = [1, -6, 35, 38, 31, 28, 12, 11, 21, 8, 29, 6]
    column = spark.createDataFrame([(value,) for value in data], schema = "temperature int")
    result = DataProcessor.categorize_temp(column)
    print(f"ACTUAL: {result}")
    assert result == ["Cold", "Very cold", "Very hot", "Very hot", "Hot", "Hot", "Mild", "Mild", "Warm", "Cold", "Hot", "Cold"]