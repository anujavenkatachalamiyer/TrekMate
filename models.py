from app import db

class User(db.Model):
    __tablename__ = 'user'
    user_id       = db.Column(db.Integer, primary_key=True, autoincrement=True)
    first_name    = db.Column(db.String(50), nullable=False)
    last_name     = db.Column(db.String(50), nullable=False)
    email         = db.Column(db.String(100), unique=True, nullable=False)
    phone         = db.Column(db.String(20))
    address       = db.Column(db.Text)
    age           = db.Column(db.Integer)
    gender        = db.Column(db.String(10))
    height        = db.Column(db.Float)
    weight        = db.Column(db.Float)
    activities    = db.Column(db.Text)
    experience    = db.Column(db.Text)
    username      = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    status        = db.Column(db.String(20), default='Active')


class Staff(db.Model):
    __tablename__       = 'staff'
    staff_id            = db.Column(db.Integer, primary_key=True, autoincrement=True)
    employee_id         = db.Column(db.String(20), unique=True)
    first_name          = db.Column(db.String(50), nullable=False)
    last_name           = db.Column(db.String(50), nullable=False)
    email               = db.Column(db.String(100), unique=True, nullable=False)
    phone               = db.Column(db.String(20), nullable=False)
    username            = db.Column(db.String(50), unique=True, nullable=False)
    password_hash       = db.Column(db.String(255), nullable=False)
    position            = db.Column(db.String(100))
    description         = db.Column(db.Text)
    img                 = db.Column(db.String(255))
    status              = db.Column(db.String(20), default='Pending')
    bmc_completed       = db.Column(db.Boolean, default=False)
    bmc_institute       = db.Column(db.String(100))
    bmc_year            = db.Column(db.Integer)
    bmc_grade           = db.Column(db.String(20))
    bmc_certificate     = db.Column(db.String(255))
    amc_completed       = db.Column(db.Boolean, default=False)
    amc_institute       = db.Column(db.String(100))
    amc_year            = db.Column(db.Integer)
    amc_grade           = db.Column(db.String(20))
    amc_certificate     = db.Column(db.String(255))
    sar_completed       = db.Column(db.Boolean, default=False)
    sar_institute       = db.Column(db.String(100))
    sar_year            = db.Column(db.Integer)
    sar_grade           = db.Column(db.String(20))
    sar_certificate     = db.Column(db.String(255))
    moi_completed       = db.Column(db.Boolean, default=False)
    moi_institute       = db.Column(db.String(100))
    moi_year            = db.Column(db.Integer)
    moi_grade           = db.Column(db.String(20))
    moi_certificate     = db.Column(db.String(255))
    other_certifications = db.Column(db.Text)
    experience          = db.Column(db.Text)


class Trek(db.Model):
    __tablename__ = 'treks'
    trek_id       = db.Column(db.Integer, primary_key=True, autoincrement=True)
    trek_name     = db.Column(db.String(100), nullable=False)
    country       = db.Column(db.String(50))
    region        = db.Column(db.String(50))
    duration      = db.Column(db.Integer)
    difficulty    = db.Column(db.String(20))
    season        = db.Column(db.String(20))
    itinerary     = db.Column(db.Text)
    image         = db.Column(db.String(255))
    status        = db.Column(db.String(20), default='Open')


class Slot(db.Model):
    __tablename__    = 'slots'
    slot_id          = db.Column(db.Integer, primary_key=True, autoincrement=True)
    trek_id          = db.Column(db.Integer, db.ForeignKey('treks.trek_id'), nullable=False)
    slot             = db.Column(db.String(50))
    start_date       = db.Column(db.Date)
    capacity         = db.Column(db.Integer)
    booked           = db.Column(db.Integer, default=0)
    available_places = db.Column(db.Integer)
    status           = db.Column(db.String(20), default='Open')
    employee_id      = db.Column(db.String(20), db.ForeignKey('staff.employee_id'))


class Booking(db.Model):
    __tablename__     = 'bookings'
    booking_id        = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id           = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    slot_id           = db.Column(db.Integer, db.ForeignKey('slots.slot_id'), nullable=False)
    participants      = db.Column(db.Integer)
    emergency_contact = db.Column(db.String(100))
    emergency_phone   = db.Column(db.String(20))
    offloading        = db.Column(db.String(10), default='No')
    food_preference   = db.Column(db.String(20), default='Vegetarian')
    comments          = db.Column(db.Text)
    status            = db.Column(db.String(20), default='Confirmed')
    booking_date      = db.Column(db.Date)


class Review(db.Model):
    __tablename__ = 'reviews'
    review_id     = db.Column(db.Integer, primary_key=True, autoincrement=True)
    booking_id    = db.Column(db.Integer, db.ForeignKey('bookings.booking_id'), nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey('user.user_id'), nullable=False)
    trek_name     = db.Column(db.String(100))
    message       = db.Column(db.Text, nullable=False)
    rating        = db.Column(db.Integer)
    month_year    = db.Column(db.String(20))


class ContactQuery(db.Model):
    __tablename__ = 'contact_queries'
    query_id      = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(100), nullable=False)
    phone         = db.Column(db.String(20))
    subject       = db.Column(db.String(200))
    question      = db.Column(db.Text, nullable=False)
    submitted_at  = db.Column(db.DateTime)
    status        = db.Column(db.String(20), default='Open')


class Admin(db.Model):
    __tablename__ = "admin"

    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)