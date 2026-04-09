# LuxeStay — Hotel Management System

A full-stack hotel booking website built with **Python Flask**, **MongoDB (PyMongo)**, **HTML**, **CSS**, and **JavaScript**.

---

## Features

- 🏨 Browse and filter available hotel rooms
- 📅 Online room booking with date selection and price calculation
- 👤 User registration & login with hashed passwords
- 📋 Personal booking dashboard per user
- 🛠 Admin panel for managing rooms and bookings
- 🌐 Responsive design with Bootstrap 5

---

## Project Structure

```
HotelManagement/
├── app.py                  # Flask application (routes, logic, seed data)
├── config.py               # App configuration (secret key, MongoDB URI)
├── requirements.txt        # Python dependencies
├── static/
│   ├── css/style.css       # Custom styles
│   ├── js/main.js          # Client-side JavaScript
│   └── images/             # Room images (add your own)
└── templates/
    ├── base.html
    ├── index.html
    ├── about.html
    ├── rooms.html
    ├── services.html
    ├── booking.html
    ├── booking_confirm.html
    ├── login.html
    ├── register.html
    ├── dashboard.html
    └── admin/
        ├── base_admin.html
        ├── admin_dashboard.html
        ├── manage_rooms.html
        └── manage_bookings.html
```

---

## Setup & Installation

### Prerequisites

- Python 3.9+
- MongoDB running locally on `localhost:27017`

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/DawoodGondal/HotelManagement.git
cd HotelManagement

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start MongoDB (if not already running)
mongod

# 5. Run the application
python app.py
```

The app will be available at **http://127.0.0.1:5000**

---

## Default Admin Credentials

| Field    | Value             |
|----------|-------------------|
| Email    | admin@hotel.com   |
| Password | admin123          |

The admin account and 6 sample rooms are seeded automatically on first startup.

---

## Routes

| Method   | Route                        | Description                      |
|----------|------------------------------|----------------------------------|
| GET      | `/`                          | Homepage with featured rooms     |
| GET      | `/about`                     | About page                       |
| GET      | `/rooms`                     | All available rooms              |
| GET      | `/services`                  | Hotel services                   |
| GET/POST | `/register`                  | User registration                |
| GET/POST | `/login`                     | User login                       |
| GET      | `/logout`                    | Logout                           |
| GET/POST | `/booking`                   | Booking form (login required)    |
| GET      | `/booking/confirm/<id>`      | Booking confirmation             |
| GET      | `/dashboard`                 | User booking history             |
| GET      | `/admin`                     | Admin dashboard                  |
| GET      | `/admin/rooms`               | Manage rooms                     |
| GET/POST | `/admin/rooms/add`           | Add a room                       |
| GET/POST | `/admin/rooms/edit/<id>`     | Edit a room                      |
| POST     | `/admin/rooms/delete/<id>`   | Delete a room                    |
| GET      | `/admin/bookings`            | Manage bookings                  |
| POST     | `/admin/bookings/update/<id>`| Update booking status            |

---

## Technology Stack

| Layer      | Technology                     |
|------------|--------------------------------|
| Backend    | Python 3, Flask 2.3            |
| Database   | MongoDB via PyMongo / Flask-PyMongo |
| Frontend   | HTML5, CSS3, Bootstrap 5, JavaScript |
| Auth       | Werkzeug password hashing, Flask sessions |

