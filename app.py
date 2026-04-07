# app.py
from flask import Flask, jsonify
from flask_cors import CORS
from db_util import fetch_all_records

app = Flask(__name__)
CORS(app)  # allows requests from frontend dev server

@app.route("/")
def home():
    return "✅ Flask backend is running"

@app.route("/api/data", methods=["GET"])
def api_data():
    data = fetch_all_records()
    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
