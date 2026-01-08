from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId
import os

app = Flask(__name__)
CORS(app)

# -------------------------
# MongoDB connection
# -------------------------
client = MongoClient("mongodb://localhost:27017/")
db = client["rtsp_overlay_db"]
collection = db["overlays"]

# -------------------------
# Health check
# -------------------------
@app.route("/")
def home():
    return jsonify({"status": "Backend running"})


# -------------------------
# SERVE HLS STREAM FILES
# -------------------------
@app.route("/hls/<path:filename>")
def serve_hls(filename):
    # Path: ../stream/hls/
    return send_from_directory("../stream/hls", filename)


# -------------------------
# CREATE overlay
# -------------------------
@app.route("/api/overlays", methods=["POST"])
def create_overlay():
    data = request.json

    overlay = {
        "type": data.get("type"),
        "content": data.get("content"),
        "x": data.get("x", 50),
        "y": data.get("y", 50),
        "width": data.get("width", 160),
        "height": data.get("height", 50),

        # NEW UI FIELDS
        "color": data.get("color", "#ffffff"),
        "fontSize": data.get("fontSize", 14)
    }

    result = collection.insert_one(overlay)
    overlay["_id"] = str(result.inserted_id)

    return jsonify(overlay)


# -------------------------
# READ all overlays
# -------------------------
@app.route("/api/overlays", methods=["GET"])
def get_overlays():
    overlays = []
    for o in collection.find():
        o["_id"] = str(o["_id"])
        overlays.append(o)

    return jsonify(overlays)


# -------------------------
# UPDATE overlay
# -------------------------
@app.route("/api/overlays/<id>", methods=["PUT"])
def update_overlay(id):
    data = request.json

    update_data = {
        "type": data.get("type"),
        "content": data.get("content"),
        "x": data.get("x"),
        "y": data.get("y"),
        "width": data.get("width"),
        "height": data.get("height"),
        "color": data.get("color"),
        "fontSize": data.get("fontSize")
    }

    # Remove None values
    update_data = {k: v for k, v in update_data.items() if v is not None}

    collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": update_data}
    )

    updated = collection.find_one({"_id": ObjectId(id)})
    updated["_id"] = str(updated["_id"])

    return jsonify(updated)


# -------------------------
# DELETE overlay
# -------------------------
@app.route("/api/overlays/<id>", methods=["DELETE"])
def delete_overlay(id):
    collection.delete_one({"_id": ObjectId(id)})
    return jsonify({"message": "Overlay deleted"})


# -------------------------
# RUN SERVER
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
