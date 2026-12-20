from flask import Blueprint, jsonify
from database.db import get_stats, get_history, clear_history

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/stats", methods=["GET"])
def stats():
    return jsonify(get_stats())


@analytics_bp.route("/history", methods=["GET"])
def history():
    return jsonify({"success": True, "history": get_history()})


@analytics_bp.route("/history", methods=["DELETE"])
def delete_history():
    clear_history()
    return jsonify({"success": True})