from app import app, db
from models import *
from datetime import date
from werkzeug.security import generate_password_hash

# added helper function to set method
def hash_password(password):
    return generate_password_hash(password, method="pbkdf2:sha256")

with app.app_context():

    db.drop_all()
    db.create_all()

    # User
    user1 = User(
        first_name="Anuja",
        last_name="V",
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
        password_hash=hash_password("hy3y73tg"),
        status="Active"
    )

    # User 2
    user2 = User(
    first_name="Rahul",
    last_name="Sharma",
    email="rahul@example.com",
    phone="+919876500001",
    address="Delhi",
    age=29,
    gender="Male",
    height=175,
    weight=72,
    activities="Trekking",
    experience="Completed several Himalayan treks",
    username="rahul",
    password_hash=hash_password("rahul123"),
    status="Active"
)
    
    # User 3
    user3 = User(
    first_name="Priya",
    last_name="Menon",
    email="priya@example.com",
    phone="+919876500002",
    address="Chennai",
    age=31,
    gender="Female",
    height=162,
    weight=58,
    activities="Running, Hiking",
    experience="Beginner trekker",
    username="priya",
    password_hash=hash_password("priya123"),
    status="Active"
)
    # Staff 1 - Approved
    staff1 = Staff(
        employee_id="TEST001",
        first_name="Dawa",
        last_name="Lama",
        email="dawa@example.com",
        phone="+9779812345678",
        username="dawa",
        password_hash=hash_password("2rwvdgvu4"),
        position="Lead Guide",
        description="Experienced high-altitude trekking guide.",
        img="dawa.jpg",
        status="Approved",

        bmc_completed=True,
        bmc_institute="NIMAS",
        bmc_year=2018,
        bmc_grade="A",
        bmc_certificate=None,

        amc_completed=True,
        amc_institute="NIMAS",
        amc_year=2019,
        amc_grade="A",
        amc_certificate=None,

        sar_completed=True,
        sar_institute="NIMAS",
        sar_year=2020,
        sar_grade="A",
        sar_certificate=None,

        moi_completed=False,

        other_certifications="Wilderness First Aid",
        experience="10 years guiding in the Khumbu region."
    )

    # Staff 2 - Pending (Employee ID none)
    staff2 = Staff(
    employee_id=None,
    first_name="Lakpa",
    last_name="Sherpa",
    email="lakpa@example.com",
    phone="+977981111111",
    username="lakpa",
    password_hash=hash_password("lakpa123"),
    position="Assistant Guide",
    description="Aspiring trek leader.",
    img="lakpa.jpg",
    status="Pending",

    bmc_completed=True,
    bmc_institute="HMI",
    bmc_year=2022,
    bmc_grade="A",

    amc_completed=False,
    sar_completed=False,
    moi_completed=False,

    other_certifications="First Aid",
    experience="Assisted on EBC treks."
)
    # Staff 3 - Approved
    staff3 = Staff(
    employee_id="TEST002",
    first_name="Nima",
    last_name="Sherpa",
    email="nima@example.com",
    phone="+977982222222",
    username="nima",
    password_hash=hash_password("nima123"),
    position="Lead Guide",
    description="High altitude expedition guide.",
    img="nima.jpg",
    status="Approved",

    bmc_completed=True,
    bmc_institute="NIMAS",
    bmc_year=2017,
    bmc_grade="A",

    amc_completed=True,
    amc_institute="NIMAS",
    amc_year=2018,
    amc_grade="A",

    sar_completed=True,
    sar_institute="NIMAS",
    sar_year=2019,
    sar_grade="A",

    moi_completed=True,
    moi_institute="NIMAS",
    moi_year=2020,
    moi_grade="A",

    other_certifications="Wilderness First Responder",
    experience="12 years guiding expeditions."
)

    # Trek 1
    trek1 = Trek(
    trek_name="Everest Base Camp",
    country="Nepal",
    region="Khumbu",
    duration=14,
    difficulty="Difficult",
    itinerary="Lukla → Namche → Tengboche → Dingboche → EBC",
    image="ebc.jpg",
    status="Open"
    )

    # Trek 2
    trek2 = Trek(
    trek_name="Annapurna Base Camp",
    country="Nepal",
    region="Annapurna",
    duration=10,
    difficulty="Moderate",
    itinerary="Pokhara → Chhomrong → ABC",
    image="abc.jpg",
    status="Open"
)
    
    trek3 = Trek(
    trek_name="Kedarkantha",
    country="India",
    region="Uttarakhand",
    duration=6,
    difficulty="Easy",
    itinerary="Sankri → Juda Ka Talab → Summit",
    image="kedarkantha.jpg",
    status="Open"
)
    db.session.add_all([user1, 
                        user2,
                        user3,
                        staff1,
                        staff2,
                        staff3,
                        trek1,
                        trek2,
                        trek3])

    db.session.commit()

    # Slot - dependant on Trek, Staff
    # Slot 1 - Everest Base Camp
    slot1 = Slot(
        trek_id=trek1.trek_id,
        slot="Spring 2027 Batch",
        start_date=date(2027, 4, 5),
        season="Spring",
        capacity=12,
        booked=3,
        status="Open",
        employee_id=staff1.employee_id
    )

    # Slot 2 - Everest Base Camp
    slot2 = Slot(
        trek_id=trek1.trek_id,
        slot="Autumn 2027 Batch",
        start_date=date(2027, 10, 10),
        season='Autumn',
        capacity=12,
        booked=5,
        status="Open",
        employee_id=staff3.employee_id
    )

    # Slot 3 - Annapurna Base Camp
    slot3 = Slot(
        trek_id=trek2.trek_id,
        slot="Autumn 2027 Batch",
        start_date=date(2027, 10, 20),
        season="Autumn",
        capacity=15,
        booked=7,
        status="Open",
        employee_id=staff1.employee_id
    )

    # Slot 4 - Kedarkantha
    slot4 = Slot(
        trek_id=trek3.trek_id,
        slot="Winter 2027 Batch",
        start_date=date(2027, 12, 15),
        season="Winter",
        capacity=20,
        booked=10,
        status="Open",
        employee_id=staff3.employee_id
    )

    # Slot 5 - Completed Everest Base Camp
    slot5 = Slot(
        trek_id=trek1.trek_id,
        slot="Spring 2026 Batch",
        start_date=date(2026, 4, 5),
        season="Spring",
        capacity=12,
        booked=12,
        status="Completed",
        employee_id=staff1.employee_id
    )

    # Slot 6 - Completed Annapurna Base Camp
    slot6 = Slot(
        trek_id=trek2.trek_id,
        slot="Autumn 2025 Batch",
        start_date=date(2025, 10, 15),
        season="Autumn",
        capacity=15,
        booked=15,
        status="Completed",
        employee_id=staff3.employee_id
    )

    db.session.add_all([slot1, slot2, slot3, slot4, slot5, slot6])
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

    booking2 = Booking(
    user_id=user2.user_id,
    slot_id=slot2.slot_id,
    participants=1,
    emergency_contact="Anita Sharma",
    emergency_phone="+919999111111",
    offloading="No",
    food_preference="Vegetarian",
    comments="",
    status="Confirmed",
    booking_date=date(2026,7,1)
    )

    booking3 = Booking(
        user_id=user3.user_id,
        slot_id=slot3.slot_id,
        participants=2,
        emergency_contact="Ravi Menon",
        emergency_phone="+919999222222",
        offloading="Yes",
        food_preference="Non-Vegetarian",
        comments="Need rental equipment.",
        status="Confirmed",
        booking_date=date(2026,7,2)
    )

    booking4 = Booking(
        user_id=user1.user_id,
        slot_id=slot4.slot_id,
        participants=1,
        emergency_contact="Ramesh V",
        emergency_phone="+919999333333",
        offloading="No",
        food_preference="Vegetarian",
        comments="",
        status="Confirmed",
        booking_date=date(2026,7,3)
    )

    booking5 = Booking(
        user_id=user1.user_id,
        slot_id=slot5.slot_id,
        participants=1,
        emergency_contact="Ramesh V",
        emergency_phone="+919999999999",
        offloading="No",
        food_preference="Vegetarian",
        comments="",
        status="Completed",
        booking_date=date(2026, 3, 15)
    )

    booking6 = Booking(
        user_id=user2.user_id,
        slot_id=slot6.slot_id,
        participants=1,
        emergency_contact="Anita Sharma",
        emergency_phone="+919999111111",
        offloading="No",
        food_preference="Vegetarian",
        comments="The trek was enjoyable overall.",
        status="Completed",
        booking_date=date(2025, 10, 1)
    )

    db.session.add_all([booking1, booking2, booking3, booking4, booking5, booking6])
    db.session.commit()

    # Review dependant on User, Booking - 5
    review1 = Review(
        booking_id=booking5.booking_id,
        user_id=user1.user_id,
        message="Excellent guides and very well organised trek.",
        rating=5
    )

    review2 = Review(
        booking_id=booking6.booking_id,
        user_id=user2.user_id,
        message="The trek was well organised and the scenery was beautiful, but I felt the pace was a little rushed on some days.",
        rating=3
    )


    db.session.add_all([review1, review2])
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
        password_hash=hash_password("gt36281bL")
    )

    db.session.add(admin1)
    db.session.commit()

