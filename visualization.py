import matplotlib.pyplot as plt
import matplotlib
import pandas as pd
import seaborn as sns
from model.services import WeatherFetcher, StorageManager
from model.data_analysis import Units
import logging
from pyspark.sql import DataFrame
from io import BytesIO
import base64

matplotlib.use("Agg")
logging.basicConfig(level=logging.INFO)
storager = StorageManager()
fetcher = WeatherFetcher()

def display_column(column: DataFrame, title: str = "") -> None:
    """Displays the data from a column from the dataframe either in a boxplot or bar graph"""
    column = column.dropna()
    unit = Units[column.name]
    if title == "":
        title = column.name
    data_type = column.dtype
    plt.figure()
    if (data_type == 'float64' or data_type == 'int64'):
        plt.boxplot(column, tick_labels=[""])        
        plt.ylabel(f"{title}: {unit}")
    elif (data_type == 'string'):
        column.value_counts().plot.bar()
        plt.xlabel(column.name)
        plt.ylabel(f"{title}: {unit}")

    plt.title(title)
    return save_plot()

def scatterplot(col1: pd.Series, col2: pd.Series, title: str) -> None:
    """Plots two quantitive datasets together"""
    if (col1.dtype == 'string' or col2.dtype == 'string'):
        logging.warning("You can only scatterplot two quantitative pieces of data")
        return
    unit1 = Units[col1.name]
    unit2 = Units[col2.name]
    plt.figure()
    plt.scatter(col1, col2)
    plt.xlabel(f"{col1.name}: {unit1}")
    plt.ylabel(f"{col2.name}: {unit2}")
    plt.title(title)
    return save_plot()

def boxplot(col1: pd.Series, col2: pd.Series, title: str) -> None:
    """Plots a categorical variable alongisde a quantitative one"""
    combined_data = {col1.name: col1, col2.name: col2}
    df = pd.DataFrame(combined_data)
    plt.figure()
    plt.title(title)
    sns.barplot(x = col1.name, y = col2.name, data = df)
    plt.show()
    return save_plot()

def grouped_barchart(col1: pd.Series, col2: pd.Series, title: str) -> None:
    """Creates a grouped bar chart for two categorical variables"""
    plt.figure()
    combined_data = {col1.name: col1, col2.name: col2}
    df = pd.DataFrame(combined_data)
    sns.countplot(df, x = col1.name, hue = col2.name)
    plt.ylabel("Frequency")
    plt.title(title)
    return save_plot()

def show_charts():
    return save_plot()

def save_plot():
    tmp_file = BytesIO()
    plt.savefig(tmp_file, format='png')
    return base64.b64encode(tmp_file.getvalue()).decode()