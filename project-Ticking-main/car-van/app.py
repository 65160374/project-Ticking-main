from flask import Flask, jsonify, render_template, request, redirect, session, url_for, flash
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, template_folder="templates")
app.secret_key = "yoursecretkey"

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "parkingdb"
}

def get_db_conn():
    return mysql.connector.connect(**DB_CONFIG)

# ---------------- API เดิม ----------------
@app.route("/api/parking_status")
def parking_status():
    conn = get_db_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT slot_index, occupied, updated_at FROM parking_status")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'user')

        if not username or not password:
            flash("Please enter username and password", "danger")
            return render_template('register.html')

        hashed = generate_password_hash(password)

        conn = get_db_conn()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO user (username, password, role) VALUES (%s, %s, %s)",
                (username, hashed, role)
            )
            conn.commit()
            flash("Register success! Please login.", "success")
            return redirect(url_for('login'))
        except Error as e:
            # ถ้า username ซ้ำ (duplicate) จะได้ error ที่อ่านได้
            if getattr(e, 'errno', None) == 1062:
                flash("Username already exists!", "danger")
            else:
                flash(f"Database error: {e}", "danger")
        finally:
            cursor.close()
            conn.close()

    return render_template('register.html')

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash("Please enter username and password", "danger")
            return render_template('login.html')

        conn = get_db_conn()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM user WHERE username=%s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash("Invalid credentials!", "danger")

    return render_template('login.html')

# ---------------- USER DASHBOARD ----------------
@app.route('/dashboard')
def user_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session['role'] != 'user':
        return redirect(url_for('admin_dashboard'))

    conn = get_db_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT slot_index, occupied, updated_at FROM parking_status")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('dashboard.html', username=session['username'], parking=rows)

# ---------------- ADMIN DASHBOARD ----------------
@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if session['role'] != 'admin':
        return redirect(url_for('user_dashboard'))

    conn = get_db_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM user")
    user = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('admin.html', username=session['username'], user=user)

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out!", "info")
    return redirect(url_for('login'))

# ---------------- INDEX ----------------
@app.route("/")
def index():
    return render_template("index.html")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    app.run(debug=True)
