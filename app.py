from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId
from datetime import datetime
from functools import wraps
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
app.config['MONGO_URI'] = Config.MONGO_URI

mongo = PyMongo(app)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        if not session.get('is_admin'):
            flash('Admin access required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated


def seed_data():
    """Seed sample rooms and admin user if collections are empty."""
    if mongo.db.rooms.count_documents({}) == 0:
        rooms = [
            {
                'name': 'Standard Single Room',
                'type': 'single',
                'price_per_night': 80,
                'capacity': 1,
                'description': 'A cozy single room with all essential amenities for a comfortable stay.',
                'amenities': ['Free Wi-Fi', 'Air Conditioning', 'TV', 'Private Bathroom'],
                'image': 'single_room.jpg',
                'available': True,
            },
            {
                'name': 'Deluxe Double Room',
                'type': 'double',
                'price_per_night': 130,
                'capacity': 2,
                'description': 'Spacious double room featuring modern decor and premium bedding.',
                'amenities': ['Free Wi-Fi', 'Air Conditioning', 'TV', 'Mini-bar', 'Private Bathroom'],
                'image': 'double_room.jpg',
                'available': True,
            },
            {
                'name': 'Luxury Suite',
                'type': 'suite',
                'price_per_night': 250,
                'capacity': 2,
                'description': 'Our finest suite with panoramic views, a living area, and premium services.',
                'amenities': ['Free Wi-Fi', 'Air Conditioning', 'Smart TV', 'Mini-bar', 'Jacuzzi', 'Room Service'],
                'image': 'suite.jpg',
                'available': True,
            },
            {
                'name': 'Family Room',
                'type': 'family',
                'price_per_night': 180,
                'capacity': 4,
                'description': 'Perfect for families — spacious layout with two queen beds and a kitchenette.',
                'amenities': ['Free Wi-Fi', 'Air Conditioning', 'TV', 'Kitchenette', 'Private Bathroom'],
                'image': 'family_room.jpg',
                'available': True,
            },
            {
                'name': 'Executive Room',
                'type': 'executive',
                'price_per_night': 200,
                'capacity': 2,
                'description': 'Designed for business travelers with a dedicated work desk and express check-in.',
                'amenities': ['Free Wi-Fi', 'Air Conditioning', 'Smart TV', 'Work Desk', 'Coffee Machine'],
                'image': 'executive_room.jpg',
                'available': True,
            },
            {
                'name': 'Penthouse Suite',
                'type': 'penthouse',
                'price_per_night': 500,
                'capacity': 4,
                'description': 'The ultimate luxury experience with a private terrace and butler service.',
                'amenities': ['Free Wi-Fi', 'Air Conditioning', 'Smart TV', 'Private Terrace', 'Butler Service', 'Jacuzzi'],
                'image': 'penthouse.jpg',
                'available': True,
            },
        ]
        mongo.db.rooms.insert_many(rooms)

    if mongo.db.users.count_documents({'email': 'admin@hotel.com'}) == 0:
        admin = {
            'name': 'Admin',
            'email': 'admin@hotel.com',
            'password': generate_password_hash('admin123'),
            'is_admin': True,
            'created_at': datetime.utcnow(),
        }
        mongo.db.users.insert_one(admin)


# ---------------------------------------------------------------------------
# Public routes
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    featured_rooms = list(mongo.db.rooms.find({'available': True}).limit(3))
    return render_template('index.html', rooms=featured_rooms)


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/rooms')
def rooms():
    all_rooms = list(mongo.db.rooms.find({'available': True}))
    return render_template('rooms.html', rooms=all_rooms)


@app.route('/services')
def services():
    return render_template('services.html')


# ---------------------------------------------------------------------------
# Auth routes
# ---------------------------------------------------------------------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        if mongo.db.users.find_one({'email': email}):
            flash('Email already registered. Please log in.', 'warning')
            return redirect(url_for('login'))

        user = {
            'name': name,
            'email': email,
            'password': generate_password_hash(password),
            'is_admin': False,
            'created_at': datetime.utcnow(),
        }
        mongo.db.users.insert_one(user)
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = mongo.db.users.find_one({'email': email})
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['is_admin'] = user.get('is_admin', False)
            flash(f"Welcome back, {user['name']}!", 'success')
            if user.get('is_admin'):
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        flash('Invalid email or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ---------------------------------------------------------------------------
# User routes
# ---------------------------------------------------------------------------

@app.route('/dashboard')
@login_required
def dashboard():
    user_bookings = list(
        mongo.db.bookings.find({'user_id': session['user_id']}).sort('created_at', -1)
    )
    # Attach room info
    for b in user_bookings:
        b['room'] = mongo.db.rooms.find_one({'_id': ObjectId(b['room_id'])})
    return render_template('dashboard.html', bookings=user_bookings)


@app.route('/booking', methods=['GET', 'POST'])
@login_required
def booking():
    rooms_list = list(mongo.db.rooms.find({'available': True}))

    if request.method == 'POST':
        room_id = request.form.get('room_id')
        check_in_str = request.form.get('check_in')
        check_out_str = request.form.get('check_out')
        guests = int(request.form.get('guests', 1))

        try:
            check_in = datetime.strptime(check_in_str, '%Y-%m-%d')
            check_out = datetime.strptime(check_out_str, '%Y-%m-%d')
        except (ValueError, TypeError):
            flash('Invalid dates provided.', 'danger')
            return render_template('booking.html', rooms=rooms_list)

        if check_out <= check_in:
            flash('Check-out date must be after check-in date.', 'danger')
            return render_template('booking.html', rooms=rooms_list)

        nights = (check_out - check_in).days
        room = mongo.db.rooms.find_one({'_id': ObjectId(room_id)})
        if not room:
            flash('Selected room not found.', 'danger')
            return render_template('booking.html', rooms=rooms_list)

        total_price = nights * room['price_per_night']

        booking_doc = {
            'user_id': session['user_id'],
            'user_name': session['user_name'],
            'user_email': session['user_email'],
            'room_id': room_id,
            'room_name': room['name'],
            'check_in': check_in,
            'check_out': check_out,
            'nights': nights,
            'guests': guests,
            'price_per_night': room['price_per_night'],
            'total_price': total_price,
            'status': 'confirmed',
            'created_at': datetime.utcnow(),
        }
        result = mongo.db.bookings.insert_one(booking_doc)
        return redirect(url_for('booking_confirm', booking_id=str(result.inserted_id)))

    # Pre-select room from query param
    selected_room_id = request.args.get('room_id', '')
    return render_template('booking.html', rooms=rooms_list, selected_room_id=selected_room_id)


@app.route('/booking/confirm/<booking_id>')
@login_required
def booking_confirm(booking_id):
    booking_doc = mongo.db.bookings.find_one({'_id': ObjectId(booking_id)})
    if not booking_doc or booking_doc['user_id'] != session['user_id']:
        flash('Booking not found.', 'danger')
        return redirect(url_for('dashboard'))
    room = mongo.db.rooms.find_one({'_id': ObjectId(booking_doc['room_id'])})
    return render_template('booking_confirm.html', booking=booking_doc, room=room)


# ---------------------------------------------------------------------------
# Admin routes
# ---------------------------------------------------------------------------

@app.route('/admin')
@admin_required
def admin_dashboard():
    total_rooms = mongo.db.rooms.count_documents({})
    total_users = mongo.db.users.count_documents({'is_admin': False})
    total_bookings = mongo.db.bookings.count_documents({})
    recent_bookings = list(mongo.db.bookings.find().sort('created_at', -1).limit(5))
    revenue_pipeline = [{'$group': {'_id': None, 'total': {'$sum': '$total_price'}}}]
    rev_result = list(mongo.db.bookings.aggregate(revenue_pipeline))
    total_revenue = rev_result[0]['total'] if rev_result else 0
    return render_template(
        'admin/admin_dashboard.html',
        total_rooms=total_rooms,
        total_users=total_users,
        total_bookings=total_bookings,
        recent_bookings=recent_bookings,
        total_revenue=total_revenue,
    )


@app.route('/admin/rooms')
@admin_required
def manage_rooms():
    all_rooms = list(mongo.db.rooms.find())
    return render_template('admin/manage_rooms.html', rooms=all_rooms)


@app.route('/admin/rooms/add', methods=['GET', 'POST'])
@admin_required
def add_room():
    if request.method == 'POST':
        amenities_raw = request.form.get('amenities', '')
        amenities = [a.strip() for a in amenities_raw.split(',') if a.strip()]
        room = {
            'name': request.form.get('name'),
            'type': request.form.get('type'),
            'price_per_night': float(request.form.get('price_per_night', 0)),
            'capacity': int(request.form.get('capacity', 1)),
            'description': request.form.get('description'),
            'amenities': amenities,
            'image': request.form.get('image', 'default_room.jpg'),
            'available': request.form.get('available') == 'on',
        }
        mongo.db.rooms.insert_one(room)
        flash('Room added successfully.', 'success')
        return redirect(url_for('manage_rooms'))
    return render_template('admin/manage_rooms.html', rooms=list(mongo.db.rooms.find()), add_mode=True)


@app.route('/admin/rooms/edit/<room_id>', methods=['GET', 'POST'])
@admin_required
def edit_room(room_id):
    room = mongo.db.rooms.find_one({'_id': ObjectId(room_id)})
    if not room:
        flash('Room not found.', 'danger')
        return redirect(url_for('manage_rooms'))

    if request.method == 'POST':
        amenities_raw = request.form.get('amenities', '')
        amenities = [a.strip() for a in amenities_raw.split(',') if a.strip()]
        mongo.db.rooms.update_one(
            {'_id': ObjectId(room_id)},
            {'$set': {
                'name': request.form.get('name'),
                'type': request.form.get('type'),
                'price_per_night': float(request.form.get('price_per_night', 0)),
                'capacity': int(request.form.get('capacity', 1)),
                'description': request.form.get('description'),
                'amenities': amenities,
                'image': request.form.get('image', room.get('image', 'default_room.jpg')),
                'available': request.form.get('available') == 'on',
            }}
        )
        flash('Room updated successfully.', 'success')
        return redirect(url_for('manage_rooms'))

    return render_template('admin/manage_rooms.html', rooms=list(mongo.db.rooms.find()), edit_room=room)


@app.route('/admin/rooms/delete/<room_id>', methods=['POST'])
@admin_required
def delete_room(room_id):
    mongo.db.rooms.delete_one({'_id': ObjectId(room_id)})
    flash('Room deleted.', 'info')
    return redirect(url_for('manage_rooms'))


@app.route('/admin/bookings')
@admin_required
def manage_bookings():
    all_bookings = list(mongo.db.bookings.find().sort('created_at', -1))
    for b in all_bookings:
        b['room'] = mongo.db.rooms.find_one({'_id': ObjectId(b['room_id'])})
    return render_template('admin/manage_bookings.html', bookings=all_bookings)


@app.route('/admin/bookings/update/<booking_id>', methods=['POST'])
@admin_required
def update_booking_status(booking_id):
    status = request.form.get('status')
    mongo.db.bookings.update_one(
        {'_id': ObjectId(booking_id)},
        {'$set': {'status': status}}
    )
    flash('Booking status updated.', 'success')
    return redirect(url_for('manage_bookings'))


# ---------------------------------------------------------------------------
# Template filters
# ---------------------------------------------------------------------------

@app.template_filter('format_date')
def format_date(value):
    if isinstance(value, datetime):
        return value.strftime('%d %b %Y')
    return value


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == '__main__':
    import os
    with app.app_context():
        seed_data()
    debug_mode = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
    app.run(debug=debug_mode)
