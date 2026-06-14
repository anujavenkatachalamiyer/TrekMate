# TrekMate

A web application for managing trekking activities, participants, trek leaders, and schedules.

## Features

- User authentication and role management
- Trek creation and management
- Participant registration
- Trek schedules and itineraries
- Staff assignment
- Booking and approval workflow
- Dashboard for admins and trek leaders

## Tech Stack

- Python
- Flask
- SQLite
- HTML/CSS
- Bootstrap
- Jinja2

## Project Structure (Tentative)
``` text
TrekMate/
│
├── app.py                     
├── config.py                   
├── models.py                  
├── requirements.txt            
├── README.md                
├── .gitignore                
│
├── instance/                  
│   └── trekking.db             
│
├── static/                            
│   ├── images/
│       ├── banner.png      
│       ├── founder.png  
│       ├── logo.png     
│   │   └── 
│
├── templates/                 
│   ├── about.html               
│   ├── base.html
│   ├── contact.html
│   ├── difficulty.html
│   ├── home.html
│   ├── terms.html
│   ├── treks.html
│   │
│   ├── admin/
│   │   ├── admin_add_trek.html
│   │   ├── admin_dashboard.html
│   │   ├── admin_edit_trek.html
│   │   ├── admin_login.html
│   │   ├── admin_staff.html
│   │   ├── admin_treks.html
│   │   └── admin_users.html
│   │
│   ├── staff/
│   │   ├── staff_dashboard.html
│   │   ├── staff_login.html
│   │   ├── staff_participants.html
│   │   ├── staff_register.html
│   │   ├── staff_trek_details.html
│   │   └── staff_update_trek.html
│   │
│   └── user/
│       ├── book_slot.html
│       ├── edit_profile.html
│       ├── leave_review.html
│       ├── login.html
│       ├── modify_booking.html
│       ├── recover_username.html
│       ├── register.html
│       ├── reset_password.html
│       ├── user_bookings.html
│       └── user_dashboard.html
│
├── routes/                    
│   ├── __init__.py
│   ├── auth.py               
│   ├── admin.py               
│   ├── staff.py              
│   └── user.py             
│
└── docs/                    
    ├── ER_diagram.png
    ├── report.pdf
    └── wireframe.pdf
```

## Installation

Clone the repository:

```bash
git clone https://github.com/21f-3001926/TrekMate.git
```

Navigate to the project directory:

```bash
cd TrekMate
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate the virtual environment:

### macOS/Linux

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```
