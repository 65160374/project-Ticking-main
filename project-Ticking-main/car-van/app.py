from flask import Flask, jsonify, render_template
import mysql.connector

app = Flask(__name__, template_folder="templates")

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "parkingdb"
}

def get_db_conn():
    return mysql.connector.connect(**DB_CONFIG)

@app.route("/api/parking_status")
def parking_status():
    conn = get_db_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT slot_index, occupied, updated_at FROM parking_status")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)

# เสิร์ฟหน้าเว็บ
@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
