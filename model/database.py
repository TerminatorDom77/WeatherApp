from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()

class ColumnStats(db.Model):
    __table_args__ = (
        db.UniqueConstraint("col_name", "city", name="uq_column_stats_col_city"),
    )
    id = db.Column(db.Integer, primary_key=True)
    col_name = db.Column(db.String(50), nullable=False)
    avg = db.Column(db.Float)
    median = db.Column(db.Float)
    mode = db.Column(db.Integer)
    std = db.Column(db.Float)
    range = db.Column(db.Integer)
    skew = db.Column(db.Float)
    outliers = db.Column(db.JSON)
    city = db.Column(db.String(50), nullable=False, default="ALL")

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password_hash = db.Column(db.String(500), nullable=False)