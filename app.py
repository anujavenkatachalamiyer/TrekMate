import os
from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy

current_dir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///" + os.path.join(current_dir, "trekmate.db")
db = SQLAlchemy()
db.init_app(app)
app.app_context().push()

from models import *

db.create_all()