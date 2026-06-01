from flask import Flask
from dotenv import load_dotenv
import os

from app.extensions import db

load_dotenv()

def create_app():
    app = Flask(__name__)
    # Connect to Database
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DB_URL")
    db.init_app(app)

    from app.routes import register_routes
    register_routes(app)

    # Cafe TABLE Configuration

    with app.app_context():
        db.create_all()

    return app