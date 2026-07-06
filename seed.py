from app import app, db
from models import *
from datetime import date
from werkzeug.security import generate_password_hash

with app.app_context():

    # User

    user1 = User(
        first_name="Anuja",
        last_name="Test",
        email="anuja@example.com",
        phone="+919876543210",
        address="Bangalore, Karnataka",
        age=34,
        gender="Female",
        height=165.0,
        weight=60.0,
        activities="Running, Trekking, Mountaineering",
        experience="Completed BMC and climbed Lobuche East",
        username="anuja",
        password_hash=generate_password_hash("hy3y73tg"),
        status="Active"
    )
    # Staff

    staff1 = Staff(
        employee_id="TEST001",
        first_name="Dawa",
        last_name="Test",
        email="dawa@example.com",
        phone="+9779812345678",
        username="dawa",
        password_hash=generate_password_hash("2rwvdgvu4"),
        position="Lead Guide",
        description="Experienced high-altitude trekking guide.",
        img="dawa.jpg",
        status="Approved",

        bmc_completed=True,
        bmc_institute="NIMAS",
        bmc_year=2018,
        bmc_grade="A",
        bmc_certificate="bmc_dawa.pdf",

        amc_completed=True,
        amc_institute="NIMAS",
        amc_year=2019,
        amc_grade="A",
        amc_certificate="amc_dawa.pdf",

        sar_completed=True,
        sar_institute="NIMAS",
        sar_year=2020,
        sar_grade="A",
        sar_certificate="sar_dawa.pdf",

        moi_completed=False,

        other_certifications="Wilderness First Aid",
        experience="10 years guiding in the Khumbu region."
    )

    # Trek
    trek1 = Trek(
    trek_name="Everest Base Camp",
    country="Nepal",
    region="Khumbu",
    duration=14,
    difficulty="Difficult",
    season="Spring",
    itinerary="Lukla → Namche → Tengboche → Dingboche → EBC",
    image="ebc.jpg",
    status="Open"
    )

    db.session.add_all([user1, staff1, trek1])
    db.session.commit()

    # Slot - dependant on Trek, Staff

    slot1 = Slot(
        trek_id=trek1.trek_id,
        slot="Spring 2027 Batch",
        start_date=date(2027, 4, 5),
        capacity=12,
        booked=3,
        available_places=9,
        status="Open",
        employee_id=staff1.employee_id
    )

    db.session.add(slot1)
    db.session.commit()

    # Booking - dependant on User, Slot

    booking1 = Booking(
        user_id=user1.user_id,
        slot_id=slot1.slot_id,
        participants=2,
        emergency_contact="Ramesh V",
        emergency_phone="+919999999999",
        offloading="No",
        food_preference="Vegetarian",
        comments="First time at altitude above 5000m.",
        status="Confirmed",
        booking_date=date(2026, 6, 10)
    )


    db.session.add(booking1)
    db.session.commit()

    # Review dependant on User, Booking

    review1 = Review(
        booking_id=booking1.booking_id,
        user_id=user1.user_id,
        trek_name="Everest Base Camp",
        message="Excellent guides and very well organised trek.",
        rating=5,
        month_year="June 2026"
    )


    db.session.add(review1)
    db.session.commit()

    # Contact
    query1 = ContactQuery(
        name="Rahul Sharma",
        email="rahul@example.com",
        phone="+919876500000",
        subject="Difficulty Level",
        question="Is Everest Base Camp suitable for a beginner runner?",
        status="Open"
    )   

    
    db.session.add(query1)
    db.session.commit()


    # Admin
    admin1 = Admin(
        username="admin",
        password_hash=generate_password_hash("gt36281bL")
    )

    db.session.add(admin1)
    db.session.commit()

