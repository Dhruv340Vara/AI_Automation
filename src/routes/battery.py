from flask import Blueprint, request, jsonify
from datetime import datetime
from threading import Condition
import time
import uuid

battery_bp = Blueprint("battery", __name__)

battery_condition = Condition()
pending_requests = {}


@battery_bp.route("/battery", methods=["GET"])
def battery():

    request_id = str(uuid.uuid4())

    with battery_condition:
        pending_requests[request_id] = {
            "claimed": False,
            "data": None
        }

        deadline = time.monotonic() + 10

        while pending_requests[request_id]["data"] is None:

            remaining = deadline - time.monotonic()

            if remaining <= 0:
                pending_requests.pop(request_id, None)

                return jsonify({
                    "success": False,
                    "message": "Android device did not respond"
                }), 504

            battery_condition.wait(timeout=remaining)

        result = pending_requests.pop(request_id)

    return jsonify({
        "success": True,
        "message": "Latest battery information retrieved",
        "data": result["data"]
    }), 200


@battery_bp.route("/battery/pending", methods=["GET"])
def pending_battery_request():

    with battery_condition:

        for request_id, item in pending_requests.items():

            if not item["claimed"] and item["data"] is None:

                item["claimed"] = True

                return jsonify({
                    "success": True,
                    "has_request": True,
                    "request_id": request_id
                }), 200

    return jsonify({
        "success": True,
        "has_request": False
    }), 200


@battery_bp.route("/battery", methods=["POST"])
def update_battery():

    try:
        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "success": False,
                "message": "Battery data is required"
            }), 400

        request_id = data.get("request_id")

        if not request_id:
            return jsonify({
                "success": False,
                "message": "Request ID is required"
            }), 400

        required_fields = [
            "percentage",
            "charging_status",
            "temperature_celsius",
            "health"
        ]

        missing_fields = [
            field for field in required_fields
            if field not in data
        ]

        if missing_fields:
            return jsonify({
                "success": False,
                "message": "Missing required battery fields",
                "missing_fields": missing_fields
            }), 400

        with battery_condition:

            item = pending_requests.get(request_id)

            if item is None or not item["claimed"]:
                return jsonify({
                    "success": False,
                    "message": "Invalid or expired request ID"
                }), 404

            data.pop("request_id", None)

            data["last_updated"] = datetime.now().isoformat()

            item["data"] = data

            battery_condition.notify_all()

        return jsonify({
            "success": True,
            "message": "Battery information updated successfully"
        }), 200

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
