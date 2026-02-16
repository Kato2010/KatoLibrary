from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Used by app.py for importing parameters
app = Flask(__name__, static_folder = "/var/data/static")
app.config["SECRET_KEY"] = "hjsyey63u6yewh683uy"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:////var/data/database.db"

db = SQLAlchemy(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"