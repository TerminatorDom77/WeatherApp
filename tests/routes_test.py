from main import app, storage_manager
from model.database import User, db
from werkzeug.security import generate_password_hash
import pytest
from unittest.mock import patch

@pytest.fixture
def test_client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    if "sqlalchemy" not in app.extensions:
        db.init_app(app)
    with app.app_context():
        db.create_all()
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["username"] = "testuser"
        yield client

@pytest.fixture
def loaded_client(test_client):
    upload_csv(test_client)
    return test_client

def upload_csv(client):
    with open("WeatherData/AustraliaWeather.csv", "rb") as f:
        return client.post("/fetch_data",
            data={"file": (f, "copy.csv")},
            content_type="multipart/form-data")

def test_home(loaded_client):
    response = loaded_client.get("/home")
    assert response.status_code == 200

def test_fetch_data_route(test_client):
    response = upload_csv(test_client)
    assert response.status_code == 200
    assert storage_manager.data is not None

def test_display_data_route(loaded_client):
    response = loaded_client.post("/display_data?column=MaxTemp")
    assert response.status_code == 200

def test_filter_route(loaded_client):
    response = loaded_client.post("/filter_data", data={"filter-column": "MaxTemp", "filter-value": "30", "comparison-type": ">", "city": "Perth"})
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) > 0
    for row in data:
        assert row["Location"] == "Perth"

def test_login_route(loaded_client):
    if not db.session.execute(db.select(User).where(User.username == "guest")).scalar_one_or_none():
        db.session.add(User(username="guest", password_hash=generate_password_hash("flask123")))
        db.session.commit()
    response = loaded_client.post("/login", data={"username": "guest", "password": "flask123"})
    print(response.data)
    assert response.status_code == 302
    assert "/choose_file" in response.headers["Location"]