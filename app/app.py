import os
import uuid
from datetime import datetime, timezone
import boto3
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

TABLE_NAME = os.environ.get("DYNAMODB_TABLE", "")
AWS_REGION = os.environ.get("AWS_REGION", "us-west-2")

# Fallback in-memory storage when running locally without AWS DynamoDB
local_sessions = []


def get_dynamo_table():
    if not TABLE_NAME:
        return None
    dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
    return dynamodb.Table(TABLE_NAME)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "database_configured": bool(TABLE_NAME)}), 200


@app.route("/api/sessions", methods=["GET"])
def get_sessions():
    table = get_dynamo_table()
    if table:
        response = table.scan(Limit=20)
        items = response.get("Items", [])
        items.sort(key=lambda x: x.get("completed_at", ""), reverse=True)
        return jsonify(items), 200
    return jsonify(local_sessions), 200


@app.route("/api/sessions", methods=["POST"])
def save_session():
    data = request.get_json(silent=True) or {}
    topic = str(data.get("topic", "General Study")).strip()
    duration_seconds = data.get("duration_seconds")

    if not topic or not isinstance(duration_seconds, int) or duration_seconds <= 0:
        return jsonify({"error": "Invalid topic or duration_seconds"}), 400

    session_item = {
        "session_id": str(uuid.uuid4()),
        "topic": topic[:100],
        "duration_seconds": duration_seconds,
        "completed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }

    table = get_dynamo_table()
    if table:
        table.put_item(Item=session_item)
    else:
        local_sessions.insert(0, session_item)

    return jsonify(session_item), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
