import pandas as pd
from typing import ClassVar, Iterator
from pyspark.sql import DataFrame
from pyspark.errors import AnalysisException
from flask import session, redirect, url_for, current_app
import pyspark.pandas as ps
import logging
import functools


logging.basicConfig( level=logging.INFO, format="%(levelname)s: %(message)s")

class Singleton:
    """For classes that only need a single instance"""
    _instance: ClassVar["Singleton | None"] = None # protected variable
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

class WeatherRowIterator():
    def __init__(self, weather_data: list[dict]):
        self.weather_data = weather_data
        self.index = 0
    def __iter__(self):
        return self
    def __next__(self):
        if self.index >= len(self.weather_data):
            raise StopIteration

        row = self.weather_data[self.index]
        self.index += 1
        return row

class WeatherFetcher(Singleton):
    """Handles extracting weather data"""
    def fetch_all_data(self, file: str, spark: any) -> DataFrame | None:
        """Reads data from a csv file."""
        try:
            dataframe: DataFrame = pd.read_csv(file)
            dataframe = spark.read.csv(file, header = True, inferSchema=True)
            return dataframe
        except OSError:
            logging.error(f"Failed to open '{file}'.")
        except AnalysisException as e:
            logging.error(f"Error reading file: {e}")
    
    def fetch_column(self, data: DataFrame, column: str) -> DataFrame:
        """Fetches a specific column of a dataframe"""
        return data.select(column)

    def fetch_column_data(self, column: DataFrame) -> Iterator[tuple[int, any]]:
        """Yields the values of a column"""
        if isinstance(column, ps.Series):
            yield from column.to_list()
        else:
            rows = column.toLocalIterator()
            for row in rows:
                yield row[0]

class DataProcessor(Singleton):
    """Processes the weather data such as doing unit conversions"""
    def normalize_data (self, data: DataFrame) -> list:
        """Converts the data to a list of dictionaries"""
        logging.info("Converted pd dataframe to dictionary")
        return [row.asDict() for row in data.toLocalIterator()]

    @staticmethod
    def convert_temp(temp: float, unit: str) -> float:
        """Converts a temperature value from celsus to fahrenheit and vice versa"""
        if unit.lower() == "c":
            return (9/5) * temp + 32
        elif unit.lower() == "f":
            return (temp - 32) * (5/9)
        else:
            logging.warning("Enter either c or f for unit conversion")
            raise ValueError("from_unit must be 'c' or 'f'")

    @staticmethod
    def convert_wind_speed(speed: float, unit: str) -> float:
        """Converts wind speed from km to miles and vice versa"""
        if unit.lower() == "km":
            return speed / 1.609
        elif unit.lower() == "mi":
            return speed * 1.609
        else:
            logging.warning("Enter either km or mi for unit conversion")
            raise ValueError("from_unit must be 'c' or 'f'")

    @staticmethod
    def categorize_temp(column: DataFrame) -> list[str]:
        """Categorizes temperature into temperature groups. Celsius temps are converted to farhenheit before grouping"""
        fetcher = WeatherFetcher()
        temp_groups: list = []
        groups = [(32, "Very cold"), (49, "Cold"),(62, "Mild"),
                 (77, "Warm"), (92, "Hot"), (float("inf"), "Very hot")]
        for val in fetcher.fetch_column_data(column):
            new_temp = DataProcessor.convert_temp(val, "c")
            temp_groups.append(next(group for limit, group in groups if new_temp < limit))
        return temp_groups

class StorageManager(Singleton):
    def __init__(self):
        self.__weather_data: DataFrame = None

    def store_data(self, data: DataFrame | dict) -> None:
        """stores data either as a dataframe or a dictionary"""
        self.__weather_data = data

    @property
    def data(self) -> DataFrame | dict:
        """getter method for weather data"""
        return self.__weather_data