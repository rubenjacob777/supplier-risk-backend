import os
import re
import hmac

import psycopg2.errors
from dotenv import load_dotenv
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

from db import get_connection
from auth import make_token

load_dotenv()
auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    code = data.get("invite_code") or ""

    # Invite code check (only enforced if REGISTRATION_CODE is set in .env)
    required_code = os.getenv("REGISTRATION_CODE")
    if required_code and not hmac.compare_digest(code.encode(), required_code.encode()):
        return jsonify({"error": "Invalid invite code"}), 403

    if not EMAIL_RE.match(email) or len(email) > 255:
        return jsonify({"error": "Please enter a valid email address"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return jsonify({"error": "Password must contain at least one letter and one number"}), 400

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (email, password_hash, role) VALUES (%s, %s, 'analyst') RETURNING user_id;",
            (email, generate_password_hash(password)),
        )
        user_id = cur.fetchone()[0]
        conn.commit()
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        return jsonify({"error": "An account with this email already exists"}), 409
    finally:
        cur.close()
        conn.close()

    return jsonify({
        "token": make_token(user_id, email, "analyst"),
        "user": {"email": email, "role": "analyst"},
    }), 201
