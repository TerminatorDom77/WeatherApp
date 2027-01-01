from werkzeug.security import generate_password_hash, check_password_hash
from model.database import User, db

def check_username(username):
    query = db.select(User).where(User.username == username)
    stored_username = db.session.execute(query).scalar_one_or_none()
    if stored_username: return True

def check_password(username, password):
    query = db.select(User).where(User.username == username)
    user =  db.session.execute(query).scalar_one_or_none()
    stored_password = user.password_hash
    return check_password_hash(stored_password, password)
    