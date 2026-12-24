from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash
from getpass import getpass

app = create_app()

with app.app_context():

    username = input("Enter admin username: ").strip()

    existing_user = User.query.filter_by(username=username).first()

    if existing_user:
        print("Admin account already exists!")

    else:
        password = getpass("Enter admin password: ")

        admin = User(
            username=username,
            password_hash=generate_password_hash(password)
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin account created successfully!")