from model.services import *
import pandas as pd
from pyspark.sql import DataFrame
from pyspark.sql import functions as F
import model.stats as stats
from model.database import ColumnStats, db

Units = {
    "Rainfall": "mm",
    "MinTemp": "°C",
    "MaxTemp": "°C",
    "Temp9am": "°C",
    "Temp3pm": "°C",
    "WindSpeed9am": "km/h",
    "WindSpeed3pm": "km/h",
    "WindGustSpeed": "km/h",
    "Humidity9am": "%",
    "Humidity3pm": "%",
    "Pressure9am": "hPa",
    "Pressure3pm": "hPa",
    "Evaporation": "mm",
    "Sunshine": "hours",
}

def filter_column(data: DataFrame, col: str, value: str, comparison_type: str, city: str = None) -> DataFrame:
    column = F.col(col)
    if comparison_type == "=":
        """Returns data that contains a certain value"""
        return data.filter((column == value) & (F.col("Location") == city))
    elif comparison_type == ">":
        return data.filter((column > value) & (F.col("Location") == city))
    elif comparison_type == "<":
        return data.filter((column < value) & (F.col("Location") == city))

def retrieve_stats(data: DataFrame, col: str, city: str):
    stats_text = ""
    if data is not None:
        series = data[col]
        if str(series.dtype) not in ("float64", "int64", "float32", "int32"):
            top = series.value_counts().head(5).to_string()
            return {"stats_text": f"top values:\n{top}"}

        city_key = city
        saved_stats = None
        query = db.select(ColumnStats).where(ColumnStats.col_name == col,
                                                ColumnStats.city == city_key)
        saved_stats = db.session.execute(query).scalar_one_or_none()
        if (saved_stats): #checking if the stats are in the database
            (avg, median, mode, std, range, skew, outliers, city_key) = (saved_stats.avg, saved_stats.median,
                    saved_stats.mode, saved_stats.std, saved_stats.range,
                    saved_stats.skew, saved_stats.outliers, saved_stats.city)
        else:
            avg = round(stats.mean(data[col]), 2)
            median = round(stats.median(data[col]), 2)
            mode = stats.mode(data[col])
            std = round(stats.std(data[col]), 2)
            range = stats.data_range(data[col])
            skew = round(stats.skew(data[col]), 2)
            outliers = stats.find_outliers(data[col])
            col_stats = ColumnStats(col_name=col, avg=avg, median=median, mode=mode, std=std,
                                    range=range, skew=skew, outliers=outliers, city=city_key)
            db.session.add(col_stats)
            db.session.commit()

        unit = Units[col]
        outliers_text = ", ".join(str(o) for o in outliers[:5])
        stats_text = f"""{col} stats: Average: {avg} {unit}\nMedian: {median}\nMode: {mode}\nStandard Deviation: {std}
                        Range: {range}\nSkewness: {skew} (- = more left skewed, + = more right skewed)
                        Some outliers {outliers_text}"""
    return {"stats_text": stats_text}