import json
import os
import certifi
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError

load_dotenv()

app = Flask(__name__)

# Task 1: Backend data file path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")

# Task 2: MongoDB Atlas connection via environment variable
MONGO_URI = os.environ.get("MONGO_URI")
client = MongoClient(MONGO_URI, tlsCAFile=certifi.where(), serverSelectionTimeoutMS=5000) if MONGO_URI else None
db = client["task_database"] if client is not None else None
collection = db["users_collection"] if db is not None else None


@app.route("/api", methods=["GET"])
def get_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        return jsonify(data), 200
    except FileNotFoundError:
        return jsonify({"error": "data.json file not found"}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON format in data.json"}), 500


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()

        if not name or not email:
            return render_template("index.html", error="Both Name and Email are required.")

        if collection is None:
            return render_template("index.html", error="Database error: MONGO_URI environment variable is not configured.")

        try:
            collection.insert_one({"name": name, "email": email})
            return redirect(url_for("success"))
        except PyMongoError as e:
            return render_template("index.html", error=f"Database error: {str(e)}")
        except Exception as e:
            return render_template("index.html", error=f"An unexpected error occurred: {str(e)}")

    return render_template("index.html")


@app.route("/success", methods=["GET"])
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
