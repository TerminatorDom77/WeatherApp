"""
This stats module provides descriptive statistics for data stored in a pandas dataframe.
Expects data to be a pandas dataframe
"""
import pyspark.pandas as ps
from model.services import WeatherFetcher

def mean(column: ps.Series) -> float:
    """Calculates the mean of a category"""
    return column.mean()

def median(column: ps.Series) -> float | int:
    """Finds the median of a category"""
    return column.median()

def mode(column: ps.Series) -> int:
    """Finds the mode of a category"""
    return column.mode().iloc[0]

def std(column: ps.Series) -> float:
    """Calculates the standard deviation of a category"""
    return column.std()

def data_range(column: ps.Series) -> int:
    """Calculates the range of a column (max-min)"""
    return column.max() - column.min()

def skew(column: ps.Series) -> float:
    """Finds the skewness of the data"""
    return column.skew()

def summary(column: ps.Series) -> ps.Series:
    """Provides the 5-number summary of the data as well as other things such
    as the distribution of the data"""
    description = column.describe()
    if isinstance(column, ps.Series):
        description = description.to_pandas()
    description.loc["skew"] = skew(column)
    return description

def find_outliers(col: ps.Series) -> list:
    """Finds outliers in a column"""
    q1 = summary(col)["25%"]
    q3 = summary(col)["75%"]
    iqr = q3 - q1
    lower_bound = q1 - iqr * 1.5
    upper_bound = q3 + iqr * 1.5
    return col[(col < lower_bound) | (col > upper_bound)].to_list()
