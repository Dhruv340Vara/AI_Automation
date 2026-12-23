from flask import Blueprint, request, jsonify
from threading import Condition
import time
import uuid

torch_bp = Blueprint("torch", __name__)

torch_condition = Condition()
pending_torch_requests = {}


# =========================
# SEND TORCH REQUEST
# =========================

@torch_bp.route("/torch", methods=["POST"])
def torch():

    data = request.get_json(silent=True) or {}
    action = str(data.get("action", "")).lower()

    if action not in ("on", "off", "toggle"):
        return jsonify({
            "success": False,
            "message": "Use action = on/off/toggle"
        }), 400

    request_id = str(uuid.uuid4())

    with torch_condition:

        pending_torch_requests[request_id] = {
            "action": action,
            "claimed": False,
            "result": None
        }

        deadline = time.monotonic() + 15

        while pending_torch_requests[request_id]["result"] is None:

            remaining = deadline - time.monotonic()

            if remaining <= 0:
                pending_torch_requests.pop(request_id, None)

                return jsonify({
                    "success": False,
                    "message": "Android device did not respond"
                }), 504

            torch_condition.wait(timeout=remaining)

        result = pending_torch_requests.pop(request_id)

    return jsonify(result["result"]), 200 if result["result"]["success"] else 500


# =========================
# ANDROID CHECKS REQUEST
# =========================

@torch_bp.route("/torch/pending", methods=["GET"])
def pending_torch_request():

    with torch_condition:

        for request_id, item in pending_torch_requests.items():

            if not item["claimed"] and item["result"] is None:

                item["claimed"] = True

                return jsonify({
                    "success": True,
                    "has_request": True,
                    "request_id": request_id,
                    "action": item["action"]
                }), 200

    return jsonify({
        "success": True,
        "has_request": False
    }), 200


# =========================
# ANDROID SENDS RESULT
# =========================

@torch_bp.route("/torch/response", methods=["POST"])
def torch_response():

    data = request.get_json(silent=True) or {}

    request_id = data.get("request_id")

    if not request_id:
        return jsonify({
            "success": False,
            "message": "Request ID is required"
        }), 400

    with torch_condition:

        item = pending_torch_requests.get(request_id)

        if item is None or not item["claimed"]:
            return jsonify({
                "success": False,
                "message": "Invalid or expired request ID"
            }), 404

        item["result"] = {
            "success": bool(data.get("success", False)),
            "message": data.get("message", "Torch operation completed"),
            "action": item["action"]
        }

        torch_condition.notify_all()

    return jsonify({
        "success": True,
        "message": "Torch response received"
    }), 200
