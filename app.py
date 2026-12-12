from flask import Flask, jsonify
from flask_cors import CORS
from db import get_connection

app = Flask(__name__)
CORS(app)

@app.route("/api/suppliers")
def suppliers():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT supplier_id, name, category, location FROM suppliers ORDER BY name;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify([
        {"id": r[0], "name": r[1], "category": r[2], "location": r[3]}
        for r in rows
    ])

if __name__ == "__main__":
    app.run(debug=True, port=5001)
