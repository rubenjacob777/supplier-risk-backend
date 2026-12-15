from datetime import date
from flask import Blueprint, jsonify, request
from db import get_connection
from auth import token_required

bp = Blueprint("data", __name__)


def parse_date(value):
    if not value:
        return None
    return date.fromisoformat(value)  # expects YYYY-MM-DD


@bp.route("/api/suppliers", methods=["POST"])
@token_required
def add_supplier():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    category = (data.get("category") or "").strip()
    location = (data.get("location") or "").strip()

    if not name:
        return jsonify({"error": "Supplier name is required"}), 400

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO suppliers (name, category, location) VALUES (%s, %s, %s) RETURNING supplier_id;",
        (name, category or None, location or None),
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": new_id}), 201


@bp.route("/api/orders", methods=["POST"])
@token_required
def add_order():
    data = request.get_json(silent=True) or {}
    try:
        supplier_id = int(data.get("supplier_id"))
        order_date = parse_date(data.get("order_date"))
        promised_date = parse_date(data.get("promised_date"))
        delivered_date = parse_date(data.get("delivered_date"))
        quantity = int(data.get("quantity"))
        amount = float(data.get("amount"))
    except (TypeError, ValueError):
        return jsonify({"error": "Please check the dates and numbers you entered"}), 400

    if not order_date or not promised_date:
        return jsonify({"error": "Order date and promised date are required"}), 400
    if quantity <= 0 or amount < 0:
        return jsonify({"error": "Quantity must be above 0 and amount cannot be negative"}), 400
    if promised_date < order_date:
        return jsonify({"error": "Promised date cannot be before the order date"}), 400
    if delivered_date and delivered_date < order_date:
        return jsonify({"error": "Delivered date cannot be before the order date"}), 400

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM suppliers WHERE supplier_id = %s;", (supplier_id,))
    if cur.fetchone() is None:
        cur.close()
        conn.close()
        return jsonify({"error": "Supplier not found"}), 404

    cur.execute(
        """INSERT INTO orders (supplier_id, order_date, promised_date, delivered_date, quantity, amount)
           VALUES (%s, %s, %s, %s, %s, %s) RETURNING order_id;""",
        (supplier_id, order_date, promised_date, delivered_date, quantity, amount),
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": new_id}), 201


@bp.route("/api/reviews", methods=["POST"])
@token_required
def add_review():
    data = request.get_json(silent=True) or {}
    try:
        supplier_id = int(data.get("supplier_id"))
        quality = int(data.get("quality"))
        communication = int(data.get("communication"))
    except (TypeError, ValueError):
        return jsonify({"error": "Please choose a quality and communication score"}), 400

    if not 1 <= quality <= 10:
        return jsonify({"error": "Quality must be between 1 and 10"}), 400
    if not 1 <= communication <= 5:
        return jsonify({"error": "Communication must be between 1 and 5"}), 400

    comment = (data.get("comment") or "").strip()[:500]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM suppliers WHERE supplier_id = %s;", (supplier_id,))
    if cur.fetchone() is None:
        cur.close()
        conn.close()
        return jsonify({"error": "Supplier not found"}), 404

    cur.execute(
        """INSERT INTO supplier_reviews (supplier_id, user_id, quality, communication, comment)
           VALUES (%s, %s, %s, %s, %s) RETURNING review_id;""",
        (supplier_id, int(request.user["sub"]), quality, communication, comment or None),
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": new_id}), 201
