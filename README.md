# Weather App Project Phase 11
This application allows a user to upload the australia weather dataset (application mostly centered around this, it didn't seem like the final project was asking for the application to work with all csv files) and perform various operations around it such as filtering specific data to get extreme weather statistics and graphing specific kinds of data like temperature or rainfall. The user must first log in before doing all of these actions.

## System Archecture
- Frontend: vanilla HTML, CSS (including bootstrap), and Javascript
- Backend, flask for the backend
- Sqlite database that stores statistical info for cities and their columns and a user account. Also uses SQLAlchemy for retrieving data
- A database will be created in a folder called instance when the app is initialized.

## Application Features
- Temperature Trends Feature: Makes a scatterplot of the city's minimum and maximum weather temperatures plotted.
- Rainfall: Shows the average precipitation for the city selected.
- Extreme Weather: Allows a user to pick a category (max temperature, min temperature, rainfall, wind speed) and select a value to see all the data that is either less than or greater than (this comparison is also chosen by the user) that value. It creates a bar graph of the top 10 extreme values of the category the user specified.


## Development Process
- I migrated a lot of my features from previous assignments for this one so most of this assignment was adding a few things, refining some features, and adding css.
- I first started by making a file upload form for uploading the australia weather csv file then migrated that to a separate page.
- Then I added a login page that allowed a user to sign in (via a pre-made account stored in a database). 
- I then added a city selection option and updated the code to make sure to display data based off the current selected city and auto update when it was changed.
- I then removed previous features I had from other assignments to focus on the three main features I had.
- For testing I only updated the filter_column function to include filtering by city and the different comparison operators.
- I use pyspark for loading in data and some filtering and analyzing (like calculting statistics) along with pandas.

## Setup and package info
- - IMPORTANT: Install the libraries with this: `pip install -r requirements.txt`
- Run web app with `python main.py`
- Runs on localhost:5000
- You may have to wait a bit for some things to load
- How to run the tests: `python -m pytest tests` from the root directory (may take quite a long time since I'm using pyspark)

## Login
- A premade user account is made. Login with the username 'guest' and the password: 'flask123'. You have to be logged in to use the application. 
- You also have to upload a dataset as well to move forward with the application

## Modules I use
- pandas
- logging
- matplotblib
- seaborn
- pyspark
- flask
- flask-sqlalchemy

### My modules
- stats (package): Provides descriptive statistics for data stored in a pandas dataframe.
Expects data to be a pandas dataframe
- services: Contains classes for data fetching, storage, processing.
- visualization: Creates the graphs
- data_analysis: Filters data, counts matches in rows, etc.
- weather_predictor: Predicts a weather type based on certain input data the user gives the machine

## Functions and Classes    	
- main(): Main function to run most of the rest of the code. Fetches weather data and prints
the pandas dataframe of it.
- Classes (services.py): WeatherFetcher, DataProcessor, StorageManager