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

# flask routes
# GENERAL
# 1
@app.route("/")
def home():
    return render_template("home.html")

# 2
@app.route("/about")
def about():
    return render_template("about.html")

# 3
@app.route("/contact")
def contact():
    return render_template("contact.html")

# 4
@app.route("/difficulty")
def difficulty():
    return render_template("difficulty.html")

# 5
@app.route("/terms")
def terms():
    return render_template("terms.html")

# 6
@app.route("/treks")
def treks():
    return render_template("treks.html")

# USER
# 7 
@app.route("user/book_slot")
def book_slot():
    return render_template("user/book_slot.html")

# 8
@app.route("user/edit_profile")
def edit_profile():
    return render_template("user/edit_profile.html")

# 9
@app.route("user/leave_review")
def leave_review():
    return render_template("user/leave_review.html")

# 10
@app.route("user/login")
def login():
    return render_template("user/login.html")

# 11
@app.route("user/modify_booking")
def modify_booking():
    return render_template("user/modify_booking.html")

# 12
@app.route("user/recover_username")
def recover_username():
    return render_template("user/recover_username.html")

# 13
@app.route("user/register")
def register():
    return render_template("user/register.html")


# 14
@app.route("user/reset_password")
def reset_password():
    return render_template("user/reset_password.html")


# 15
@app.route("user/user_bookings")
def user_bookings():
    return render_template("user/user_bookings.html")


# 16
@app.route("user/user_dashboard")
def user_dashboard():
    return render_template("user/user_dashboard.html")

# STAFF
# 17
@app.route("staff/staff_dashboard")
def staff_dashboard():
    return render_template("staff/staff_dashboard.html")

# 18
@app.route("staff/staff_login")
def staff_login():
    return render_template("staff/staff_login.html")

# 19
@app.route("staff/staff_participants")
def staff_participants():
    return render_template("staff/staff_participants.html")

# 20
@app.route("staff/staff_register")
def staff_register():
    return render_template("staff/staff_register.html")



