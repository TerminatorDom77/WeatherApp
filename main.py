"""
Fetches weather data from a csv file and allows options to show the stats of it, graphs of it, analysis, etc.
"""
from werkzeug.security import generate_password_hash
from model.services import *
from model.database import db, User
from visualization import *
from model.data_analysis import *
from pyspark.sql import SparkSession
from flask import Flask, render_template, redirect, url_for, request, session, jsonify
from pandas.api.types import is_numeric_dtype
from login import check_password, check_username
import json
import os

app = Flask(__name__)
app.secret_key = "77WeatherCool"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///weather.db' #add model folder
storage_manager = StorageManager()
spark = SparkSession.builder.master("local[*]").appName("WeatherApp").config("spark.ui.enabled", "false").getOrCreate()
app.storage_manager = storage_manager

protected_routes = {"/display_data", "/fetch_data", "/calculate_stats", "/load_cities", '/filter_data'}

@app.before_request
def check_login_data():
    if request.path in protected_routes:
        if not session.get('username'):
            return redirect(url_for("login_page"))
        if request.path != "/fetch_data" and storage_manager.data is None:
            return redirect(url_for("choose_file"))

@app.route("/")
def index():
    if 'username' not in session:
        return redirect(url_for("login_page"))
    if storage_manager.data is None:
        return redirect(url_for("choose_file"))
    return redirect(url_for("home"))

@app.route("/choose_file")
def choose_file():
    return render_template("file_upload.html")

@app.route("/home")
def home():
    if 'username' not in session:
        return redirect(url_for("login_page"))
    if storage_manager.data is None:
        return redirect(url_for("choose_file"))
    return render_template("index.html")

@app.route("/login_page")
def login_page():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")
    if not check_username(username): return "wrong_username"
    if not check_password(username, password): return "wrong_password"
    session['username'] = username
    return redirect(url_for("choose_file"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_page"))

@app.route("/fetch_data", methods=["POST"])
def fetch_data():
    weather_fetcher = WeatherFetcher()
    file = request.files["file"]
    file_path = os.path.join("WeatherData", file.filename)
    file.save(file_path)
    data = weather_fetcher.fetch_all_data(file_path, spark)
    if (data is None):
        return "data_not_found"
    storage_manager.store_data(data)
    return render_template("index.html")

@app.route("/fetch_columns", methods=["GET"])
def fetch_columns():
    data = storage_manager.data
    if data is None:
        return {"columns": []}
    return {"columns": data.columns}

@app.route("/display_data", methods=["POST"])
def display_data():
    data = storage_manager.data
    column1 = request.args.get("column")
    column2 = request.args.get("column2")
    city = request.args.get("city")
    if not city:
        return "Please select a city"
    filtered_data = request.args.get('filteredData')
    img = None
    if data != None:
        plot_data = data.toPandas()
        if (filtered_data): 
            plot_data = pd.DataFrame(json.loads(filtered_data))
        if city: plot_data = plot_data[plot_data["Location"] == city]
        if column2:
            col1_data= plot_data[column1]
            col2_data = plot_data[column2]
            if is_numeric_dtype(col1_data) and is_numeric_dtype(col2_data):
                img = scatterplot(col1_data, col2_data, f"{column1} and {column2}")
            elif is_numeric_dtype(col1_data) and not is_numeric_dtype(col2_data) or not is_numeric_dtype(col1_data) and is_numeric_dtype(col2_data):
                img = boxplot(plot_data[column2], plot_data[column1], f"{column2} and {column1}")
            elif not is_numeric_dtype(col1_data) and not is_numeric_dtype(col2_data):
                img = grouped_barchart(plot_data[column1], plot_data[column2], f"{column1} and {column2}")
        else:
            if filtered_data:
                top_data = pd.DataFrame(json.loads(filtered_data))
                rank = pd.Series(range(1, len(top_data) + 1), name="Rank").astype(str)
                img = boxplot(rank, top_data[column1], f"Top or Bottom 10 Extreme Values: {column1}")
            else:
                img = display_column(plot_data[column1])
    else:
        return None
    stats_text = retrieve_stats(plot_data, column1, city)["stats_text"]
    if column2:
        stats_text += "\n\n" + retrieve_stats(plot_data, column2, city)["stats_text"]
    return {"img": img, "stats_text": stats_text}

@app.route("/calculate_stats", methods=["POST"])
def calculate_stats_route():
    data = storage_manager.data
    col = request.args.get("column")
    stats_text = retrieve_stats(data, col)["stats_text"]
    return stats_text

@app.route("/filter_data", methods=["POST"])
def filter_data():
    data = storage_manager.data
    if data != None:
        filter_col = request.form.get("filter-column")
        filter_val = float(request.form.get("filter-value"))
        comparison_type = request.form.get("comparison-type")
        city = request.form.get("city")
        filtered_data = filter_column(data, filter_col, filter_val, comparison_type, city).limit(10).toJSON().collect()
        filtered_data = [json.loads(row) for row in filtered_data]
    return filtered_data

@app.route("/load_cities", methods=["GET"])
def load_cities():
    rows = storage_manager.data.select("Location").distinct().collect()
    cities = []
    for row in rows:
        cities.append(row["Location"])
    return jsonify(cities)

if __name__ == "__main__":
    db.init_app(app)
    with app.app_context():
        db.create_all()
        query = db.select(User).where(User.username == 'guest')
        if not db.session.execute(query).scalar_one_or_none():
            db.session.add(User(username="guest", password_hash=generate_password_hash("flask123")))
            db.session.commit()
    app.run(debug = True, use_reloader=True)