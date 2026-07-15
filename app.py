import os
from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for,
    abort
)
from flask_sqlalchemy import SQLAlchemy
from datetime import date
from dotenv import load_dotenv
from werkzeug.security import check_password_hash, generate_password_hash

current_dir = os.path.abspath(os.path.dirname(__file__))
load_dotenv()

app = Flask(__name__)

# secret key to store session cookies
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

# db config
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///" + os.path.join(current_dir, "trekmate.db")
db = SQLAlchemy()

from models import *

db.init_app(app)
app.app_context().push()

db.create_all()

# flask routes
# PUBLIC
# 1 - No DB
@app.route("/")
def home():
    return render_template("home.html")

# 2 - staff, reviews - join with bookings, treks, slots
@app.route("/about")
def about():
    staff = (
    db.session.query(
        Staff.first_name,
        Staff.last_name,
        Staff.position,
        Staff.description,
        Staff.img
    )
    .filter(Staff.status == "Approved")
    .all()
)
    
    reviews = (
    db.session.query(
        Review.message,
        Trek.trek_name,
        Booking.booking_date,
        User.first_name,
        Review.rating
        )
    .join(User, Review.user_id == User.user_id)
    .join(Booking, Review.booking_id == Booking.booking_id)
    .join(Slot, Booking.slot_id == Slot.slot_id)
    .join(Trek, Slot.trek_id == Trek.trek_id)
    .filter(Review.rating > 3)
    .limit(3)
    .all()
)
    return render_template("about.html",
                           staff=staff, 
                           reviews=reviews)

# 3 - No DB
@app.route("/contact")
def contact():
    return render_template("contact.html")

# 4 - No DB
@app.route("/difficulty")
def difficulty():
    return render_template("difficulty.html")

# 5 - No DB
@app.route("/terms")
def terms():
    return render_template("terms.html")

# 6 - countries, regions, treks, slots
@app.route("/treks")
def treks():

    # 1. Read Filter values
    country = request.args.get("country")
    region = request.args.get("region")
    duration = request.args.get("duration")
    difficulty = request.args.get("difficulty")
    season = request.args.get("season")
    status = request.args.get("status")

    # 2. Countries dropdown
    countries = (
        db.session.query(Trek.country)
        .filter(Trek.status == "Open")
        .distinct()
        .all()
    )
    countries = [c.country for c in countries]

    # 3. Regions dropdown
    regions_query = (
        db.session.query(Trek.region)
        .filter(Trek.status == "Open")
    )

    if country:
        regions_query = regions_query.filter(Trek.country == country)

    regions = [r.region for r in regions_query.distinct().all()]

    # 4. Treks query
    treks = (db.session.query(
        Trek.trek_name,
        Trek.trek_id,
        Trek.country,
        Trek.region,
        Trek.duration,
        Trek.difficulty,
        Trek.itinerary,
        Trek.image,
        Trek.status
    )
    .join(Slot, Trek.trek_id == Slot.trek_id)
)

    # 5. Apply filters
    if status:
        treks = treks.filter(Trek.status == status)
    else:
        treks = treks.filter(Trek.status == "Open")

    if country:
        treks = treks.filter(Trek.country == country)

    if region:
        treks = treks.filter(Trek.region == region)

    if difficulty:
        treks = treks.filter(Trek.difficulty == difficulty)

    if season:
        treks = treks.filter(Slot.season == season)

    if duration == "7-10":
        treks = treks.filter(Trek.duration.between(7, 10))
    elif duration == "11-15":
        treks = treks.filter(Trek.duration.between(11, 15))
    elif duration == "15+":
        treks = treks.filter(Trek.duration >= 15)

    treks = treks.distinct(Trek.trek_id).all()

    # 6. Slots
    slots = (
        db.session.query(
            Slot.trek_id,
            Slot.slot_id,
            Slot.slot,
            Slot.status,
            Slot.season,
            Slot.booked,
            Slot.capacity
        )
    )

    # Apply season filter
    if season:
        slots = slots.filter(Slot.season == season)
    
    if status:
        slots = slots.filter(Slot.status == status)
    
    slots = slots.all()

    return render_template("treks.html", 
                           countries=countries, 
                           regions=regions, 
                           treks=treks, 
                           slots=slots,
                           country=country,
                           region=region,
                           duration=duration,
                           difficulty=difficulty,
                           season=season,
                           status=status)

# USER
# 7 - slot_id in route, treks, slots
## book if slots available
@app.route("/user/book_slot/<int:slot_id>", methods=["GET", "POST"])
def book_slot(slot_id):

    if "user_id" not in session:
        return redirect(url_for("login"))
    
    if request.method == "POST":

        slot_model = Slot.query.get_or_404(slot_id)

        participants = max(1, int(request.form["participants"]))

        available_places = slot_model.capacity - slot_model.booked

        if participants > available_places:
            return render_template(
                "user/book_slot.html",
                slot=slot_model,
                error="Not enough slots available"
            )
        
        # check that bookings are only made to open slots and where capacity < booked
        if slot_model.status != "Open":
            abort(400)

        if slot_model.booked >= slot_model.capacity:
            abort(400)

        booking = Booking(
            user_id=session["user_id"],
            slot_id=slot_model.slot_id,
            participants=participants,
            emergency_contact=request.form["emergency_contact"],
            emergency_phone=request.form["emergency_phone"],
            offloading=request.form["offloading"],
            food_preference=request.form["food_preference"],
            comments=request.form["comments"],
            status="Confirmed",
            booking_date=date.today()
        )

        db.session.add(booking)

        slot_model.booked += participants

        db.session.commit()

        return redirect(url_for("user_bookings"))

    slot = (
        db.session.query(
            Slot.slot_id,
            Slot.start_date,
            Slot.capacity,
            Slot.booked,
            (Slot.capacity - Slot.booked).label("available_places"),
            Trek.trek_name,
            Trek.country,
            Trek.region,
            Trek.duration,
            Trek.difficulty,
            Trek.image
        )
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .filter(Slot.slot_id == slot_id)
        .first()
    )

    return render_template(
        "user/book_slot.html",
        slot=slot
    )

# 8 - get, update users table
@app.route("/user/edit_profile", methods=["GET", "POST"])
def edit_profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get_or_404(session["user_id"])

    if request.method == "POST":

        # Personal Information
        user.first_name = request.form["first_name"]
        user.last_name = request.form["last_name"]
        user.email = request.form["email"]
        user.phone = request.form["phone"]
        user.address = request.form["address"]
        user.age = int(request.form["age"])
        user.gender = request.form["gender"]

        # Fitness Information
        user.height = float(request.form["height"])
        user.weight = float(request.form["weight"])
        user.activities = request.form["activities"]
        user.experience = request.form["experience"]

        # Update password (if provided)
        password = request.form.get("password")
        if password:
            user.password_hash = generate_password_hash(password)

        db.session.commit()

        return redirect(url_for("user_dashboard"))

    return render_template(
        "user/edit_profile.html",
        user=user
    )

# 9 - bookings, treks (join with slot_id to link to treks)
## update reviews table
@app.route("/user/leave_review/<int:booking_id>", methods=["GET", "POST"])
def leave_review(booking_id):

    # protected route
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        # Get the booking from bookings with booking_id and user_id
        booking = Booking.query.filter_by(booking_id=booking_id, user_id=session["user_id"]).first_or_404()

        # Get trek name to input into reviews table
        slot = Slot.query.get_or_404(booking.slot_id)
        trek = Trek.query.get_or_404(slot.trek_id)

        # Check no duplicate reviews
        existing_review = Review.query.filter_by(booking_id=booking_id).first()
        if existing_review:
            return redirect(url_for("user_bookings"))

        # Create review
        review = Review(
            booking_id=booking.booking_id,
            user_id=session["user_id"],
            trek_name=trek.trek_name,
            rating=request.form["rating"],
            message=request.form["message"],
            month_year=date.today().strftime("%B %Y")
        )
        # add new record
        db.session.add(review)
        db.session.commit()

        return redirect(url_for("user_bookings"))

    booking = (
        db.session.query(
            Booking.booking_id,
            Trek.trek_name
        )
        .join(Slot, Booking.slot_id == Slot.slot_id)
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .filter(Booking.booking_id == booking_id)
        .first()
    )

    return render_template(
        "user/leave_review.html",
        booking=booking
    )
# 10 - User Login
@app.route("/user/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        # Find user by username
        user = User.query.filter_by(
            username=request.form["username"]
        ).first()

        # Validate password
        if user and check_password_hash(
            user.password_hash,
            request.form["password"]
        ):

            # Active users can login
            if user.status == "Active":

                session["user_id"] = user.user_id

                return redirect(url_for("user_dashboard"))

            # Blacklisted
            if user.status == "Blacklisted":
                return render_template(
                    "user/login.html",
                    error="Your account has been blacklisted. Please contact the administrator."
                )

            # Removed
            if user.status == "Removed":
                return render_template(
                    "user/login.html",
                    error="Your account has been removed."
                )

        # Invalid credentials
        return render_template(
            "user/login.html",
            error="Invalid username or password."
        )

    return render_template("user/login.html")

# USER LOGOUT
@app.route("/user/logout")
def user_logout():
    session.pop("user_id", None)
    return redirect(url_for("login"))


# 11 - Modify booking
@app.route("/user/modify_booking/<int:booking_id>", methods=["GET", "POST"])
def modify_booking(booking_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    booking = (
        db.session.query(
            Booking.booking_id,
            Booking.slot_id,
            Booking.participants,
            Booking.food_preference,
            Booking.offloading,
            Trek.trek_name
        )
        .join(Slot, Booking.slot_id == Slot.slot_id)
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .filter(Booking.booking_id == booking_id)
        .first_or_404()
    )

    if request.method == "POST":

        booking_model = Booking.query.get_or_404(booking_id)

        # check that booking to be modified is not cancelled.
        if booking_model.status == "Cancelled":
            abort(400)
        slot = Slot.query.get_or_404(booking_model.slot_id)

        new_participants = int(request.form["participants"])

        # Available places after accounting for current booking
        available_places = (
            slot.capacity
            - slot.booked
            + booking_model.participants
        )

        if new_participants > available_places:
            return render_template(
                "user/modify_booking.html",
                booking=booking,
                error="Not enough slots available."
            )

        # Update slot count
        slot.booked = (
            slot.booked
            - booking_model.participants
            + new_participants
        )

        # Update booking
        booking_model.participants = new_participants
        booking_model.food_preference = request.form["food_preference"]
        booking_model.offloading = request.form["offloading"]

        db.session.commit()

        return redirect(url_for("user_bookings"))

    return render_template(
        "user/modify_booking.html",
        booking=booking
    )

# 11.2 Cancel route
@app.route("/user/cancel_booking/<int:booking_id>", methods=["POST"])
def cancel_booking(booking_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    booking = Booking.query.filter_by(
        booking_id=booking_id,
        user_id=session["user_id"]
    ).first_or_404()

    # if booking is already cancelled, show error
    if booking.status == "Cancelled":
        abort(400)

    slot = Slot.query.get_or_404(booking.slot_id)

    # Release the booked places
    slot.booked -= booking.participants

    # Update status
    booking.status = "Cancelled"

    db.session.commit()

    return redirect(url_for("user_bookings"))

# 12 - check users table and retrieve username
@app.route("/user/recover_username", methods=["GET", "POST"])
def recover_username():

    if request.method == "POST":

        user = User.query.filter_by(
            email=request.form["email"]
        ).first()

        if user:
            return render_template(
                "user/recover_username.html",
                username=user.username
            )

        return render_template(
            "user/recover_username.html",
            error="No account found with the email address."
        )

    return render_template("user/recover_username.html")

# 13 - users
@app.route("/user/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        # Password confirmation
        if request.form["password"] != request.form["confirm_password"]:
            return render_template(
                "user/register.html",
                error="Passwords do not match."
            )

        # Username already exists
        existing_username = User.query.filter_by(
            username=request.form["username"]
        ).first()

        if existing_username:
            return render_template(
                "user/register.html",
                error="Username already exists."
            )

        # Email already exists
        existing_email = User.query.filter_by(
            email=request.form["email"]
        ).first()

        if existing_email:
            return render_template(
                "user/register.html",
                error="Email is already registered."
            )

        # Create user
        user = User(
            first_name=request.form["first_name"],
            last_name=request.form["last_name"],
            email=request.form["email"],
            phone=request.form["phone"],
            username=request.form["username"],
            password_hash=generate_password_hash(request.form["password"]),
            status="Active"
        )

        db.session.add(user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("user/register.html")


# 14 - update users
@app.route("/reset_password", methods=["GET", "POST"])
def reset_password():

    if request.method == "POST":

        # Check passwords match
        if request.form["password"] != request.form["confirm_password"]:
            return render_template(
                "reset_password.html",
                error="Passwords do not match."
            )

        # Find user with username and email
        user = User.query.filter_by(
            username=request.form["username"],
            email=request.form["email"]
        ).first()

        if not user: # if not found, add error
            return render_template(
                "reset_password.html",
                error="Username and email do not match."
            )

        # Hash + update password
        user.password_hash = generate_password_hash(
            request.form["password"]
        )

        db.session.commit()

        return redirect(url_for("login"))

    return render_template("reset_password.html")


# 15 - bookings, date
@app.route("/user/user_bookings")
def user_bookings():

    if "user_id" not in session:
        return redirect(url_for("login"))

    bookings = (
        db.session.query(
            Booking.booking_id,
            Booking.booking_date,
            Booking.status,
            Trek.trek_name,
            Trek.country,
            Trek.difficulty,
            Slot.start_date
        )
        .join(Slot, Booking.slot_id == Slot.slot_id)
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .filter(Booking.user_id == session["user_id"])
        .order_by(Booking.booking_date.desc())
        .all()
    )

    return render_template(
        "user/user_bookings.html",
        bookings=bookings,
        today=date.today()
    )


# 16 - users
@app.route("/user/user_dashboard")
def user_dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = (
        User.query
        .filter_by(user_id=session["user_id"])
        .first()
    )

    return render_template(
        "user/user_dashboard.html",
        user=user
    )

# STAFF
# 17 - staff, slots and treks + session
@app.route("/staff/staff_dashboard")
def staff_dashboard():

    if "employee_id" not in session:
        return redirect(url_for("staff_login"))

    staff = (
        db.session.query(
            Staff.first_name,
            Staff.employee_id,
            Staff.status
        )
        .filter_by(employee_id=session["employee_id"])
        .first()
    )

    treks = (
        db.session.query(
            Slot.slot_id,
            Trek.trek_name,
            Slot.start_date,
            Slot.status
        )
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .filter(Slot.employee_id == session["employee_id"])
        .all()
    )

    return render_template(
        "staff/staff_dashboard.html",
        staff=staff,
        treks=treks
    )

# 18 - Staff Login
@app.route("/staff/login", methods=["GET", "POST"])
def staff_login():

    if request.method == "POST":

        # Get staff by username
        staff = Staff.query.filter_by(
            username=request.form["username"]
        ).first()

        # Check username and password
        if staff and check_password_hash(
            staff.password_hash,
            request.form["password"]
        ):

            # Pending approval
            if staff.status == "Pending":
                return render_template(
                    "staff/staff_login.html",
                    error="Your application is awaiting administrator approval."
                )

            # Blacklisted
            if staff.status == "Blacklisted":
                return render_template(
                    "staff/staff_login.html",
                    error="Your staff account has been blacklisted. Please contact the administrator."
                )

            # Removed
            if staff.status == "Removed":
                return render_template(
                    "staff/staff_login.html",
                    error="Your staff account has been removed."
                )

            # Approved staff
            if staff.status == "Approved":

                session["employee_id"] = staff.employee_id

                return redirect(url_for("staff_dashboard"))

        return render_template(
            "staff/staff_login.html",
            error="Invalid username or password."
        )

    return render_template("staff/staff_login.html")

# STAFF LOGOUT
@app.route("/staff/logout")
def staff_logout():
    session.pop("employee_id", None)
    return redirect(url_for("staff_login"))

# 19 - slots, treks, bookings, user
@app.route("/staff/staff_participants/<int:slot_id>")
def staff_participants(slot_id):

    if "employee_id" not in session:
        return redirect(url_for("staff_login"))

    participants = (
        db.session.query(
            Trek.trek_name,
            Slot.slot_id,
            Slot.start_date,
            Slot.season,
            Booking.booking_id,
            User.first_name,
            User.last_name,
            User.email,
            User.phone,
            Booking.participants,
            Booking.emergency_contact,
            Booking.emergency_phone,
            Booking.food_preference,
            Booking.offloading,
            Booking.status
        )
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .join(Booking, Slot.slot_id == Booking.slot_id)
        .join(User, Booking.user_id == User.user_id)
        .filter(
            Slot.slot_id == slot_id,
            Slot.employee_id == session["employee_id"]
        )
        .all()
    )

    return render_template(
        "staff/staff_participants.html",
        participants=participants
    )

# 20 - staff
from werkzeug.security import generate_password_hash

@app.route("/staff/register", methods=["GET", "POST"])
def staff_register():

    if request.method == "POST":

        # check passwords match
        if request.form["password"] != request.form["confirm_password"]:
            return render_template(
                "staff/staff_register.html",
                error="Passwords do not match."
            )

        # username/email already exists
        existing = Staff.query.filter_by(
            username=request.form["username"]
        ).first()

        if existing:
            return render_template(
                "staff/staff_register.html",
                error="Username already exists."
            )

        staff = Staff(

            # Generated after admin approval
            employee_id=None,

            # Personal details
            first_name=request.form["first_name"],
            last_name=request.form["last_name"],
            email=request.form["email"],
            phone=request.form["phone"],
            username=request.form["username"],
            password_hash=generate_password_hash(request.form["password"]),
            position=request.form["position"],
            description=request.form["description"],

            # File uploads (store filename for now)
            img=None,

            # Pending until admin approves
            status="Pending",

            # BMC
            bmc_completed="bmc_completed" in request.form,
            bmc_institute=request.form["bmc_institute"],
            bmc_year=request.form["bmc_year"] or None,
            bmc_grade=request.form["bmc_grade"],
            bmc_certificate=None,

            # AMC
            amc_completed="amc_completed" in request.form,
            amc_institute=request.form["amc_institute"],
            amc_year=request.form["amc_year"] or None,
            amc_grade=request.form["amc_grade"],
            amc_certificate=None,

            # SAR
            sar_completed="sar_completed" in request.form,
            sar_institute=request.form["sar_institute"],
            sar_year=request.form["sar_year"] or None,
            sar_grade=request.form["sar_grade"],
            sar_certificate=None,

            # MOI
            moi_completed="moi_completed" in request.form,
            moi_institute=request.form["moi_institute"],
            moi_year=request.form["moi_year"] or None,
            moi_grade=request.form["moi_grade"],
            moi_certificate=None,

            # Other
            other_certifications=request.form["other_certifications"],
            experience=request.form["experience"]
        )

        db.session.add(staff)
        db.session.commit()

        return redirect(url_for("staff_login"))

    return render_template("staff/staff_register.html")

# 21 - slot + trek details
@app.route("/staff/staff_trek_details/<int:slot_id>")
def staff_trek_details(slot_id):

    if "employee_id" not in session:
        return redirect(url_for("staff_login"))

    slot = (
        db.session.query(
            Slot.slot_id,
            Slot.start_date,
            Slot.season,
            Slot.capacity,
            Slot.booked,
            (Slot.capacity - Slot.booked).label("available_places"),
            Slot.status,
            Trek.trek_name,
            Trek.country,
            Trek.region,
            Trek.duration,
            Trek.difficulty,
            Trek.itinerary,
            Trek.image
        )
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .filter(
            Slot.slot_id == slot_id,
            Slot.employee_id == session["employee_id"]
        )
        .first_or_404()
    )

    return render_template(
        "staff/staff_trek_details.html",
        slot=slot
    )

# 22 - Update assigned slot
@app.route("/staff/update_trek/<int:slot_id>", methods=["GET", "POST"])
def staff_update_trek(slot_id):

    if "employee_id" not in session:
        return redirect(url_for("staff_login"))

    # Get slot and verify ownership
    slot = (
        db.session.query(
            Slot.slot_id,
            Slot.employee_id,
            Slot.start_date,
            Slot.season,
            Slot.capacity,
            Slot.booked,
            (Slot.capacity - Slot.booked).label("available_places"),
            Slot.status,
            Trek.trek_name
        )
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .filter(Slot.slot_id == slot_id)
        .first_or_404()
    )

    # Only assigned guide can update
    if slot.employee_id != session["employee_id"]:
        return redirect(url_for("staff_dashboard"))

    if request.method == "POST":

        # Retrieve ORM object for updating
        slot_model = Slot.query.get_or_404(slot_id)

        new_capacity = int(request.form["capacity"])

        # Capacity cannot be less than booked
        if new_capacity < slot_model.booked:

            return render_template(
                "staff/staff_update_trek.html",
                slot=slot,
                error="Capacity cannot be less than the number of booked participants."
            )

        slot_model.capacity = new_capacity
        slot_model.status = request.form["status"]

        db.session.commit()

        return redirect(url_for("staff_dashboard"))

    return render_template(
        "staff/staff_update_trek.html",
        slot=slot
    )

# ADMIN
# 23 - add to treks
@app.route("/admin/add_trek", methods=["GET", "POST"])
def admin_add_trek():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    if request.method == "POST":

        trek = Trek(
            trek_name=request.form["trek_name"],
            country=request.form["country"],
            region=request.form["region"],
            duration=int(request.form["duration"]),
            difficulty=request.form["difficulty"],
            itinerary=request.form["itinerary"],
            image=request.form["image"] or None,
            status=request.form["status"]
        )

        db.session.add(trek)
        db.session.commit()

        return redirect(url_for("admin_treks"))

    return render_template("admin/admin_add_trek.html")

# 24 - Query from treks, users, staff and bookings to show summary stats
@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    total_treks = Trek.query.filter(Trek.status != "Cancelled").count()

    total_users = User.query.filter(
        User.status != "Removed"
    ).count()

    total_staff = Staff.query.filter(
        Staff.status != "Removed"
    ).count()

    total_bookings = Booking.query.filter(
        Booking.status != "Cancelled"
    ).count()

    return render_template(
        "admin/admin_dashboard.html",
        total_treks=total_treks,
        total_users=total_users,
        total_staff=total_staff,
        total_bookings=total_bookings
    )

# 25 - routed to trek_id, treks,slots,staff
@app.route("/admin/admin_edit_trek/<int:trek_id>")
def admin_edit_trek(trek_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    trek = (
        db.session.query(
            Trek.trek_id,
            Trek.trek_name,
            Trek.country,
            Trek.region,
            Trek.duration,
            Trek.difficulty,
            Trek.image,
            Trek.itinerary,
            Trek.status
        )
        .filter_by(trek_id=trek_id)
        .first()
    )

    if trek is None:
        abort(404)

    slots = (
        db.session.query(
            Slot.slot_id,
            Slot.trek_id,
            Slot.start_date,
            Slot.capacity,
            Slot.booked,
            Slot.season,
            (Slot.capacity - Slot.booked).label("available_places"),
            Slot.status,
            Slot.employee_id
        )
        .filter_by(trek_id=trek_id)
        .all()
    )

    approved_staff = (
        db.session.query(
            Staff.employee_id,
            Staff.first_name,
            Staff.last_name
        )
        .filter_by(status="Approved")
        .all()
    )

    has_slots = len(slots) > 0

    return render_template(
        "admin/admin_edit_trek.html",
        trek=trek,
        slots=slots,
        approved_staff=approved_staff,
        has_slots=has_slots
    )

# 25.1 update trek in treks
@app.route("/admin/update_trek/<int:trek_id>", methods=["POST"])
def admin_update_trek(trek_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    trek = Trek.query.get_or_404(trek_id)

    trek.trek_name = request.form["trek_name"]
    trek.country = request.form["country"]
    trek.region = request.form["region"]
    trek.duration = int(request.form["duration"])
    trek.difficulty = request.form["difficulty"]
    trek.image = request.form["image"]
    trek.itinerary = request.form["itinerary"]
    trek.status = request.form["status"]

    db.session.commit()

    return redirect(url_for("admin_edit_trek", trek_id=trek_id))

# 25.2 - Delete trek
@app.route("/admin/delete_trek/<int:trek_id>", methods=["POST"])
def admin_delete_trek(trek_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    trek = Trek.query.get_or_404(trek_id)

    # Safety check
    if Slot.query.filter_by(trek_id=trek_id).first():
        abort(400)

    db.session.delete(trek)
    db.session.commit()

    return redirect(url_for("admin_treks"))

# 25.3 - Update existing slot in slots
@app.route("/admin/update_slot/<int:slot_id>", methods=["POST"])
def admin_update_slot(slot_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    slot = Slot.query.get_or_404(slot_id)

    slot.start_date = request.form["start_date"]
    # check capacity > booked
    new_capacity = int(request.form["capacity"])

    if new_capacity < slot.booked:
        return redirect(url_for(
            "admin_edit_trek",
            trek_id=slot.trek_id
        ))

    slot.capacity = new_capacity
    slot.season = request.form["season"]
    slot.status = request.form["status"]

    employee = request.form["employee_id"]

    slot.employee_id = employee if employee else None

    db.session.commit()

    return redirect(url_for("admin_edit_trek", trek_id=slot.trek_id))

# 25.4 - add new slot in slots
@app.route("/admin/add_slot/<int:trek_id>", methods=["POST"])
def admin_add_slot(trek_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    employee = request.form["employee_id"]

    slot = Slot(
        trek_id=trek_id,
        start_date=request.form["start_date"],
        capacity=int(request.form["capacity"]),
        booked=0,
        season=request.form["season"],
        status=request.form["status"],
        employee_id=employee if employee else None
    )

    db.session.add(slot)
    db.session.commit()

    return redirect(url_for("admin_edit_trek", trek_id=trek_id))

# 25.5 - delete slot
@app.route("/admin/delete_slot/<int:slot_id>", methods=["POST"])
def admin_delete_slot(slot_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    slot = Slot.query.get_or_404(slot_id)

    if slot.booked > 0:
        abort(400)

    trek_id = slot.trek_id

    db.session.delete(slot)
    db.session.commit()

    return redirect(url_for("admin_edit_trek", trek_id=trek_id))

# 26
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        # Get admin object using username
        admin = Admin.query.filter_by(
            username=request.form["username"]
        ).first()

        # Check password
        if admin and check_password_hash(
            admin.password_hash,
            request.form["password"]
        ):

            # Store session
            session["admin_id"] = admin.admin_id

            # Redirect to dashboard
            return redirect(url_for("admin_dashboard"))

        return render_template(
            "admin/admin_login.html",
            error="Invalid username or password."
        )

    return render_template("admin/admin_login.html")

# 27. admin logout
@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    return redirect(url_for("admin_login"))

# 28 - staff
@app.route("/admin/admin_staff")
def admin_staff():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))
    
    query = request.args.get("q", "")

    staff = Staff.query

    # seach function
    if query:
        staff = staff.filter(
            db.or_(
                Staff.first_name.ilike(f"%{query}%"),
                Staff.last_name.ilike(f"%{query}%"),
                Staff.employee_id.ilike(f"%{query}%")
            )
        )

    pending_staff = staff.filter_by(status="Pending").all()
    approved_staff = staff.filter_by(status="Approved").all()

    return render_template(
        "admin/admin_staff.html",
        pending_staff=pending_staff,
        approved_staff=approved_staff
    )

# 28.1 - approve staff - assigned employee id and status changed to approved
@app.route("/admin/approve_staff/<int:staff_id>", methods=["POST"])
def admin_approve_staff(staff_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    staff = Staff.query.get_or_404(staff_id)

    staff.status = "Approved"
    staff.employee_id = f"TM{staff.staff_id:04d}"

    db.session.commit()

    return redirect(url_for("admin_staff"))

# 28.2 - reject staff - deleted from staff
@app.route("/admin/reject_staff/<int:staff_id>", methods=["POST"])
def admin_reject_staff(staff_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    staff = Staff.query.get_or_404(staff_id)

    db.session.delete(staff)
    db.session.commit()

    return redirect(url_for("admin_staff"))

# 28.3 - remove staff - deleted from staff
@app.route("/admin/remove_staff/<int:staff_id>", methods=["POST"])
def admin_remove_staff(staff_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    staff = Staff.query.get_or_404(staff_id)

    staff.status = "Removed"
    db.session.commit()

    return redirect(url_for("admin_staff"))

# 28.4 - blacklist staff - remove from staff
@app.route("/admin/blacklist_staff/<int:staff_id>", methods=["POST"])
def admin_blacklist_staff(staff_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    staff = Staff.query.get_or_404(staff_id)

    staff.status = "Blacklisted"

    db.session.commit()

    return redirect(url_for("admin_staff"))


# 29 - treks
@app.route("/admin/admin_treks")
def admin_treks():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))
    
    query = request.args.get("q", "")
    
    treks = (
        db.session.query(
            Trek.trek_id,
            Trek.trek_name,
            Trek.country,
            Trek.region,
            Trek.duration,
            Trek.difficulty,
            Trek.status
        )
    )

    # search function
    if query:
        treks = treks.filter(Trek.trek_name.ilike(f"%{query}%")
        )
    
    treks=treks.all() # get rows from object

    return render_template(
        "admin/admin_treks.html",
        treks=treks
    )

# 30 - user
@app.route("/admin/admin_users")
def admin_users():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))
    
    query = request.args.get("q","")

    users = (
        db.session.query(
            User.user_id,
            User.first_name,
            User.last_name,
            User.email,
            User.phone,
            User.username,
            User.status
        )
    )

    # search function
    if query:
        users = users.filter(
            db.or_(
                User.first_name.ilike(f"%{query}%"),
                User.last_name.ilike(f"%{query}%")
            )
        )

    users = users.all()

    return render_template(
        "admin/admin_users.html",
        users=users
    )

# 30.1 - remove user - delete from users
@app.route("/admin/remove_user/<int:user_id>", methods=["POST"])
def admin_remove_user(user_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    user = User.query.get_or_404(user_id)

    user.status = "Removed"
    db.session.commit()

    return redirect(url_for("admin_users"))

# 30.2 - blacklist user - change status in users
@app.route("/admin/blacklist_user/<int:user_id>", methods=["POST"])
def admin_blacklist_user(user_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    user = User.query.get_or_404(user_id)

    user.status = "Blacklisted"

    db.session.commit()

    return redirect(url_for("admin_users"))


# 31. Admin view bookings
@app.route("/admin/bookings")
def admin_bookings():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    bookings = (
        db.session.query(
            Booking.booking_id,
            Booking.booking_date,
            Booking.status,
            Booking.participants,
            Booking.food_preference,
            Booking.offloading,
            User.first_name,
            User.last_name,
            Trek.trek_name,
            Slot.start_date
        )
        .join(User, Booking.user_id == User.user_id)
        .join(Slot, Booking.slot_id == Slot.slot_id)
        .join(Trek, Slot.trek_id == Trek.trek_id)
        .order_by(Booking.booking_date.desc())
        .all()
    )

    return render_template(
        "admin/admin_bookings.html",
        bookings=bookings
    )

# RUN APP
if __name__ == "__main__":
    app.run(debug=True)
