from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import datetime
import json
import uuid

app = Flask(__name__)
app.secret_key = "secret123"

DATABASE = "database.db"


# ================= DATABASE CONNECTION =================
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ================= CREATE TABLES =================
def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        email TEXT,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders(
        order_id TEXT PRIMARY KEY,
        username TEXT,
        name TEXT,
        address TEXT,
        phone TEXT,
        items TEXT,
        total_amount REAL,
        payment_method TEXT,
        timestamp TEXT
    )
    """)

    conn.commit()
    conn.close()


init_db()


# ================= PRODUCT DATA =================
products = {
    'non_veg_pickles': [
        {'id': 1, 'name': 'Chicken Pickle', 'weights': {'250': 600, '500': 1200, '1000': 1800}},
        {'id': 2, 'name': 'Fish Pickle', 'weights': {'250': 200, '500': 400, '1000': 800}},
        {'id': 3, 'name': 'Gongura Mutton', 'weights': {'250': 400, '500': 800, '1000': 1600}},
        {'id': 4, 'name': 'Mutton Pickle', 'weights': {'250': 400, '500': 800, '1000': 1600}},
        {'id': 5, 'name': 'Gongura Prawns', 'weights': {'250': 600, '500': 1200, '1000': 1800}},
        {'id': 6, 'name': 'Chicken Pickle (Gongura)', 'weights': {'250': 350, '500': 700, '1000': 1050}}
    ],
    'veg_pickles': [
        {'id': 7, 'name': 'Traditional Mango Pickle', 'weights': {'250': 150, '500': 280, '1000': 500}},
        {'id': 8, 'name': 'Zesty Lemon Pickle', 'weights': {'250': 120, '500': 220, '1000': 400}},
        {'id': 9, 'name': 'Tomato Pickle', 'weights': {'250': 130, '500': 240, '1000': 450}},
        {'id': 10, 'name': 'Kakarakaya Pickle', 'weights': {'250': 130, '500': 240, '1000': 450}},
        {'id': 11, 'name': 'Chintakaya Pickle', 'weights': {'250': 130, '500': 240, '1000': 450}},
        {'id': 12, 'name': 'Spicy Pandu Mirchi', 'weights': {'250': 130, '500': 240, '1000': 450}}
    ],  # Add your veg pickle products here
    'snacks': [
        {'id': 7, 'name': 'Banana Chips', 'weights': {'250': 300, '500': 600, '1000': 800}},
        {'id': 8, 'name': 'Crispy Aam-Papad', 'weights': {'250': 150, '500': 300, '1000': 600}},
        {'id': 9, 'name': 'Crispy Chekka Pakodi', 'weights': {'250': 50, '500': 100, '1000': 200}},
        {'id': 10, 'name': 'Boondhi Acchu', 'weights': {'250': 300, '500': 600, '1000': 900}},
        {'id': 11, 'name': 'Chekkalu', 'weights': {'250': 350, '500': 700, '1000': 1000}},
        {'id': 12, 'name': 'Ragi Laddu', 'weights': {'250': 350, '500': 700, '1000': 1000}},
        {'id': 13, 'name': 'Dry Fruit Laddu', 'weights': {'250': 500, '500': 1000, '1000': 1500}},
        {'id': 14, 'name': 'Kara Boondi', 'weights': {'250': 250, '500': 500, '1000': 750}},
        {'id': 15, 'name': 'Gavvalu', 'weights': {'250': 250, '500': 500, '1000': 750}},
        {'id': 16, 'name': 'Kaju Chikki', 'weights': {'250': 250, '500': 500, '1000': 750}},
        {'id': 17, 'name': 'PeaNut Chikki', 'weights': {'250': 250, '500': 500, '1000': 750}},
        {'id': 18, 'name': 'Rava Laddu', 'weights': {'250': 250, '500': 500, '1000': 750}}
    ]        # Add your snack products here
}



# ================= ROUTES =================
@app.route('/')
def index():
    return render_template("index.html")


# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == "POST":

        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user['password'], password):

            session['logged_in'] = True
            session['username'] = username
            session['cart'] = []

            return redirect(url_for("home"))

        return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


# ================= SIGNUP =================
@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == "POST":

        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        try:
            conn = get_db()

            conn.execute(
                "INSERT INTO users(username,email,password) VALUES(?,?,?)",
                (username, email, password)
            )

            conn.commit()
            conn.close()

            return redirect(url_for("login"))

        except:
            return render_template("signup.html", error="Username already exists")

    return render_template("signup.html")


# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("login"))


# ================= HOME =================
@app.route('/home')
def home():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    return render_template("home.html")


# ================= PRODUCTS =================
@app.route('/non_veg_pickles')
def non_veg_pickles():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    return render_template(
        "non_veg_pickles.html",
        products=products['non_veg_pickles']
    )


@app.route('/veg_pickles')
def veg_pickles():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    return render_template(
        "veg_pickles.html",
        products=products['veg_pickles']
    )


@app.route('/snacks')
def snacks():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    return render_template(
        "snacks.html",
        products=products['snacks']
    )


# ================= CART =================
@app.route('/cart')
def cart():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    return render_template("cart.html")


# ================= CHECKOUT =================
@app.route('/checkout', methods=['GET', 'POST'])
def checkout():

    if not session.get("logged_in"):
        return redirect(url_for("login"))

    if request.method == "POST":

        name = request.form['name']
        address = request.form['address']
        phone = request.form['phone']
        payment = request.form['payment']

        cart_data = request.form['cart_data']
        total = request.form['total_amount']

        if not phone.isdigit() or len(phone) != 10:
            return render_template("checkout.html", error="Invalid phone number")

        order_id = str(uuid.uuid4())

        conn = get_db()

        conn.execute("""
        INSERT INTO orders VALUES(?,?,?,?,?,?,?,?,?)
        """, (
            order_id,
            session['username'],
            name,
            address,
            phone,
            cart_data,
            total,
            payment,
            datetime.now().isoformat()
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("success"))

    return render_template("checkout.html")


# ================= SUCCESS =================
@app.route('/success')
def success():
    return render_template("success.html")


# ================= RUN APP =================
if __name__ == "__main__":
    app.run(debug=True)