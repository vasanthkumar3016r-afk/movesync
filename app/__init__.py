import ssl
import os

from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.engine import URL
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()


def create_app():

    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    # Database Connection
    app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME")
    )

    # TiDB Cloud SSL Connection
    if os.getenv("DB_PORT") == "4000":
        app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "connect_args": {
                "ssl": ssl.create_default_context()
            }
        }

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    from app import models
    from app.models import Vehicle, Driver, Trip, User
    from app.auth.routes import auth

    app.register_blueprint(auth)

    # Dashboard
    @app.route("/")
    def home():

        if "user_id" not in session:
            return redirect("/login")

        total_vehicles = Vehicle.query.count()

        available_vehicles = Vehicle.query.filter_by(
            status="Available"
        ).count()

        busy_vehicles = Vehicle.query.filter_by(
            status="Busy"
        ).count()

        total_drivers = Driver.query.count()

        available_drivers = Driver.query.filter_by(
            status="Available"
        ).count()

        active_trips = Trip.query.filter_by(
            status="In Transit"
        ).count()

        completed_trips = Trip.query.filter_by(
            status="Delivered"
        ).count()

        return render_template(
            "dashboard.html",
            total_vehicles=total_vehicles,
            available_vehicles=available_vehicles,
            busy_vehicles=busy_vehicles,
            total_drivers=total_drivers,
            available_drivers=available_drivers,
            active_trips=active_trips,
            completed_trips=completed_trips
        )

    # Vehicles Page
    @app.route("/vehicles")
    def vehicles():

        if "user_id" not in session:
            return redirect("/login")

        all_vehicles = Vehicle.query.all()

        return render_template(
            "vehicles.html",
            vehicles=all_vehicles
        )

    # Add Vehicle Page
    @app.route("/add-vehicle", methods=["GET", "POST"])
    def add_vehicle():

        if "user_id" not in session:
            return redirect("/login")

        if request.method == "POST":

            vehicle = Vehicle(
                vehicle_number=request.form["vehicle_number"],
                vehicle_type=request.form["vehicle_type"],
                vehicle_model=request.form["vehicle_model"],
                status=request.form["status"]
            )

            db.session.add(vehicle)
            db.session.commit()

            return redirect("/vehicles")

        return render_template("add_vehicle.html")

    # Drivers Page
    @app.route("/drivers")
    def drivers():

        if "user_id" not in session:
            return redirect("/login")

        all_drivers = Driver.query.all()

        return render_template(
            "drivers.html",
            drivers=all_drivers
        )

    # Add Driver Page
    @app.route("/add-driver", methods=["GET", "POST"])
    def add_driver():

        if "user_id" not in session:
            return redirect("/login")

        if request.method == "POST":

            driver = Driver(
                driver_name=request.form["driver_name"],
                phone_number=request.form["phone_number"],
                licence_number=request.form["licence_number"],
                status=request.form["status"]
            )

            db.session.add(driver)
            db.session.commit()

            return redirect("/drivers")

        return render_template("add_driver.html")

    # Trips Page
    @app.route("/trips")
    def trips():

        if "user_id" not in session:
            return redirect("/login")

        all_trips = Trip.query.all()

        return render_template(
            "trips.html",
            trips=all_trips
        )

    # Public Tracking Page
    @app.route("/tracking", methods=["GET", "POST"])
    def tracking():

        trip = None

        if request.method == "POST":

            tracking_id = request.form[
                "tracking_id"
            ].strip().upper()

            trip = Trip.query.filter_by(
                tracking_id=tracking_id
            ).first()

        return render_template(
            "tracking.html",
            trip=trip
        )

    # Add Trip Page
    @app.route("/add-trip", methods=["GET", "POST"])
    def add_trip():

        if "user_id" not in session:
            return redirect("/login")

        if request.method == "POST":

            new_trip = Trip(
                vehicle_id=request.form["vehicle_id"],
                driver_id=request.form["driver_id"],
                source=request.form["source"],
                destination=request.form["destination"],
                status="Pending"
            )

            db.session.add(new_trip)
            db.session.commit()

            new_trip.tracking_id = f"MS{new_trip.id:04d}"

            db.session.commit()

            return redirect("/trips")

        return render_template("add_trip.html")

    # Update Trip Status
    @app.route("/update-trip-status", methods=["POST"])
    def update_trip_status():

        if "user_id" not in session:
            return redirect("/login")

        trip_id = request.form["trip_id"]
        new_status = request.form["status"]

        allowed_statuses = [
            "Pending",
            "In Transit",
            "Delivered",
            "Cancelled"
        ]

        if new_status not in allowed_statuses:
            return redirect("/trips")

        trip = Trip.query.get(trip_id)

        if trip:

            trip.status = new_status

            vehicle = Vehicle.query.get(trip.vehicle_id)
            driver = Driver.query.get(trip.driver_id)

            if new_status == "In Transit":

                if vehicle:
                    vehicle.status = "Busy"

                if driver:
                    driver.status = "Busy"

            else:

                other_vehicle_trips = Trip.query.filter(
                    Trip.vehicle_id == trip.vehicle_id,
                    Trip.status == "In Transit",
                    Trip.id != trip.id
                ).first()

                other_driver_trips = Trip.query.filter(
                    Trip.driver_id == trip.driver_id,
                    Trip.status == "In Transit",
                    Trip.id != trip.id
                ).first()

                if vehicle and not other_vehicle_trips:
                    vehicle.status = "Available"

                if driver and not other_driver_trips:
                    driver.status = "Available"

            db.session.commit()

        return redirect("/trips")

    return app