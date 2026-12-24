from flask import Blueprint, render_template, request, redirect, session, flash
from werkzeug.security import check_password_hash
from app.models import User

auth = Blueprint("auth", __name__)


# Admin Login
@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):

            session["user_id"] = user.id
            session["username"] = user.username

            return redirect("/")

        flash("Invalid username or password!")

    return render_template("login.html")


# Admin Logout
@auth.route("/logout")
def logout():

    session.clear()

    return redirect("/login")