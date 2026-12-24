from app import db


# Vehicle Model
class Vehicle(db.Model):
    __tablename__ = "vehicles"

    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20), unique=True, nullable=False)
    vehicle_type = db.Column(db.String(50))
    vehicle_model = db.Column(db.String(100))
    status = db.Column(db.String(20), default="Available")


# Driver Model
class Driver(db.Model):
    __tablename__ = "drivers"

    id = db.Column(db.Integer, primary_key=True)
    driver_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(15))
    licence_number = db.Column(db.String(30), unique=True)
    status = db.Column(db.String(20), default="Available")


# Trip Model
class Trip(db.Model):
    __tablename__ = "trips"

    id = db.Column(db.Integer, primary_key=True)
    tracking_id = db.Column(db.String(20), unique=True, nullable=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"))
    driver_id = db.Column(db.Integer, db.ForeignKey("drivers.id"))
    source = db.Column(db.String(100))
    destination = db.Column(db.String(100))
    start_time = db.Column(db.DateTime)
    expected_arrival = db.Column(db.DateTime)
    status = db.Column(db.String(30), default="Pending")


# Admin User Model
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)