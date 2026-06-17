import os
from flask import Flask
from flask import render_template
from flask import request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trekmate.db"

db = SQLAlchemy(app)


from models import *
with app.app_context():
    db.create_all()