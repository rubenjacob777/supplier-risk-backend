from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import check_password_hash
from db import get_connection
from auth import make_token, token_required
from data_routes import bp
from auth_routes import auth_bp
from rating import calculate_rating

app = Flask(__name__)
CORS(app)


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT user_id, email, password_hash, role FROM users WHERE email = %s;", (email,))
    user = cur.fetchone()
    cur.close()
    conn.close()

    if user is None or not check_password_hash(user[2], password):
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({
        "token": make_token(user[0], user[1], user[3]),
        "user": {"email": user[1], "role": user[3]},
    })


@app.route("/api/suppliers")
@token_required
def suppliers():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT s.supplier_id, s.name, s.category, s.location,
               COUNT(o.order_id) AS total_orders,
               COUNT(o.delivered_date) AS delivered_orders,
               COUNT(*) FILTER (WHERE o.delivered_date > o.promised_date) AS late_orders,
               COALESCE(AVG(GREATEST(o.delivered_date - o.promised_date, 0))
                        FILTER (WHERE o.delivered_date IS NOT NULL), 0) AS avg_delay
        FROM suppliers s
        LEFT JOIN orders o ON o.supplier_id = s.supplier_id
        GROUP BY s.supplier_id
        ORDER BY s.name;
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    result = []
    for r in rows:
        rating = calculate_rating(r[5], r[6], float(r[7]))
        result.append({
            "id": r[0], "name": r[1], "category": r[2], "location": r[3],
            "total_orders": r[4], "delivered_orders": r[5], "late_orders": r[6],
            "rating": rating,
            "risk_level": rating["risk_level"] if rating else None,
        })
    return jsonify(result)


@app.route("/api/suppliers/<int:supplier_id>")
@token_required
def supplier_detail(supplier_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT supplier_id, name, category, location FROM suppliers WHERE supplier_id = %s;",
        (supplier_id,),
    )
    s = cur.fetchone()
    if s is None:
        cur.close()
        conn.close()
        return jsonify({"error": "Supplier not found"}), 404

    cur.execute("""
        SELECT order_id, order_date, promised_date, delivered_date, quantity, amount
        FROM orders WHERE supplier_id = %s ORDER BY order_date DESC;
    """, (supplier_id,))
    orders = cur.fetchall()
    cur.close()
    conn.close()

    order_list = []
    for o in orders:
        days_late = (o[3] - o[2]).days if o[3] and o[2] else None
        order_list.append({
            "id": o[0],
            "order_date": o[1].isoformat() if o[1] else None,
            "promised_date": o[2].isoformat() if o[2] else None,
            "delivered_date": o[3].isoformat() if o[3] else None,
            "quantity": o[4],
            "amount": float(o[5]) if o[5] is not None else None,
            "days_late": days_late,
        })

    delivered = [o for o in order_list if o["days_late"] is not None]
    late = sum(1 for o in delivered if o["days_late"] > 0)
    avg_delay = (sum(max(o["days_late"], 0) for o in delivered) / len(delivered)) if delivered else 0
    rating = calculate_rating(len(delivered), late, avg_delay)

    return jsonify({
        "id": s[0], "name": s[1], "category": s[2], "location": s[3],
        "total_orders": len(order_list), "delivered_orders": len(delivered),
        "late_orders": late,
        "rating": rating,
        "risk_level": rating["risk_level"] if rating else None,
        "orders": order_list,
    })


app.register_blueprint(bp)
app.register_blueprint(auth_bp)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
