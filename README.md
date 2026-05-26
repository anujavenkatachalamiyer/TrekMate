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
│   ├── css/
│   │   └── style.css           
│   ├── images/
│   │   └── (trek photos, logo, etc.)
│
├── templates/                 
│   ├── base.html               
│   ├── login.html
│   ├── register.html
│   │
│   ├── admin/
│   │   ├── dashboard.html
│   │   ├── manage_treks.html
│   │   ├── manage_staff.html
│   │   ├── view_users.html
│   │   └── view_bookings.html
│   │
│   ├── staff/
│   │   ├── dashboard.html
│   │   ├── trek_details.html
│   │   └── participants.html
│   │
│   └── user/
│       ├── dashboard.html
│       ├── browse_treks.html
│       ├── booking_history.html
│       └── profile.html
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
