from flask import Blueprint, request, jsonify
from datetime import datetime
from threading import Condition
import time
import uuid

device_bp = Blueprint("device", __name__)

device_condition = Condition()
pending_device_requests = {}


# =========================
# GET DEVICE INFORMATION
# =========================

@device_bp.route("/device", methods=["GET"])
def device():

    request_id = str(uuid.uuid4())

    with device_condition:

        pending_device_requests[request_id] = {
            "claimed": False,
            "data": None
        }

        deadline = time.monotonic() + 10

        while pending_device_requests[request_id]["data"] is None:

            remaining = deadline - time.monotonic()

            if remaining <= 0:
                pending_device_requests.pop(request_id, None)

                return jsonify({
                    "success": False,
                    "message": "Android device did not respond"
                }), 504

            device_condition.wait(timeout=remaining)

        result = pending_device_requests.pop(request_id)

    return jsonify({
        "success": True,
        "message": "Device information retrieved successfully",
        "data": result["data"]
    }), 200


# =========================
# ANDROID CHECKS REQUEST
# =========================

@device_bp.route("/device/pending", methods=["GET"])
def pending_device_request():

    with device_condition:

        for request_id, item in pending_device_requests.items():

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


# =========================
# ANDROID SENDS DEVICE INFO
# =========================

@device_bp.route("/device/response", methods=["POST"])
def device_response():

    data = request.get_json(silent=True) or {}

    request_id = data.get("request_id")

    if not request_id:
        return jsonify({
            "success": False,
            "message": "Request ID is required"
        }), 400

    required_fields = [
        "manufacturer",
        "model",
        "android_version",
        "sdk",
        "device",
        "board",
        "cpu",
        "kernel"
    ]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        return jsonify({
            "success": False,
            "message": "Missing device information fields",
            "missing_fields": missing_fields
        }), 400

    with device_condition:

        item = pending_device_requests.get(request_id)

        if item is None or not item["claimed"]:
            return jsonify({
                "success": False,
                "message": "Invalid or expired request ID"
            }), 404

        data.pop("request_id", None)
        data.pop("success", None)

        data["last_updated"] = datetime.now().isoformat()

        item["data"] = data

        device_condition.notify_all()

    return jsonify({
        "success": True,
        "message": "Device information received successfully"
    }), 200
