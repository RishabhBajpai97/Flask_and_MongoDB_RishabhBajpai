
import os
from flask import Flask, jsonify, request
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash
from utils import read_users_from_file, write_users_to_file

# Load environment variables
load_dotenv()

app = Flask(__name__)

# MongoDB Atlas connection
MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("DATABASE_NAME", "my_flask_db")

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

db = client[DATABASE_NAME]

# Collections
users_collection = db["users"]


@app.route("/")
def home():
    return jsonify({
        "message": "Flask application is running!"
    })

@app.route("/api", methods=["GET"])
def get_users():
    try:
        data = read_users_from_file()

        return jsonify(data), 200

    except Exception as e:
        app.logger.exception("Error reading users file")
        return jsonify({
            "error": "Unable to retrieve users"
        }), 500



@app.route("/signup", methods=["POST"])
def signup():
    try:
        request_data = request.get_json()

        if not isinstance(request_data, dict):
            return jsonify({"error": "Invalid JSON request"}), 400

        name = request_data.get("name")
        email = request_data.get("email")
        password = request_data.get("password")

        if not name or not email or not password:
            return jsonify({"error": "Missing required fields"}), 400

        # Normalize email
        email = email.strip().lower()

        # Hash password
        hashed_password = generate_password_hash(password)

        # Create user document
        user = {
            "name": name.strip(),
            "email": email,
            "password": hashed_password
        }
        file_user = {
            "name": name.strip(),
            "email": email,
        }
        write_users_to_file(file_user)
        # Insert into MongoDB
        result = users_collection.insert_one(user)

        return jsonify({
            "message": "User signed up successfully!",
            "user_id": str(result.inserted_id)
        }), 201

    except Exception as e:
        return jsonify({
            "error": "Email already registered"
        }), 409

    except Exception as e:
        app.logger.exception("Error occurred during signup")
        return jsonify({
            "error": "Error occurred while signing up user"
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
