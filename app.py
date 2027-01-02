import os
import mysql.connector
from dotenv import load_dotenv
from flask import Flask, render_template, request,session,redirect
from werkzeug.security import generate_password_hash,check_password_hash

load_dotenv()
app=Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

def get_db():
    return mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password=os.getenv("Db_PASSWORD"),
        database="campus_food",
    )
@app.route("/")
def home():
    db=get_db()
    cur=db.cursor(dictionary=True)
    cur.execute("SELECT id,name,price FROM menu_items WHERE is_available=TRUE")
    items=cur.fetchall()
    
    db.close()
    return render_template("menu.html",items=items)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = ""
    if request.method == "POST":
        db = get_db()
        cur = db.cursor()
        try:
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (request.form["name"], request.form["email"],
                 generate_password_hash(request.form["password"])),
            )
            db.commit()
            return "Account created!"
        except mysql.connector.IntegrityError:
            error = "This email is already registered."
        finally:
            db.close()
    return render_template("signup.html", error=error)
@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE email = %s", (request.form["email"],))
        user = cur.fetchone()
        db.close()
        if user and check_password_hash(user["password_hash"], request.form["password"]):
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect("/")
        error = "Wrong email or password."
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/add/<int:item_id>", methods=["POST"])
def add_to_cart(item_id):
    if "user_id" not in session:
        return redirect("/login")
    cart = session.get("cart", {})
    key = str(item_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart
    return redirect("/")

@app.route("/cart")
def view_cart():
    if "user_id" not in session:
        return redirect("/login")
    db = get_db()
    cur = db.cursor(dictionary=True)
    items, total = [], 0
    for item_id, qty in session.get("cart", {}).items():
        cur.execute("SELECT name, price FROM menu_items WHERE id = %s", (item_id,))
        item = cur.fetchone()
        if item:
            item["qty"] = qty
            total += item["price"] * qty
            items.append(item)
    db.close()
    return render_template("cart.html", items=items, total=total)
@app.route("/order", methods=["POST"])
def place_order():
    if "user_id" not in session:
        return redirect("/login")
    cart = session.get("cart", {})
    if not cart:
        return redirect("/cart")

    db = get_db()
    cur = db.cursor()
    try:
        cur.execute("INSERT INTO orders (user_id) VALUES (%s)", (session["user_id"],))
        order_id = cur.lastrowid
        for item_id, qty in cart.items():
            cur.execute(
                "SELECT price FROM menu_items WHERE id = %s AND is_available = TRUE",
                (item_id,))
            row = cur.fetchone()
            if row is None:
                raise ValueError("Item not available")
            cur.execute(
                "INSERT INTO order_items (order_id, item_id, quantity, unit_price) "
                "VALUES (%s, %s, %s, %s)",
                (order_id, item_id, qty, row[0]))
        db.commit()
    except ValueError:
        db.rollback()
        return "Sorry, an item in your cart is no longer available."
    finally:
        db.close()

    session.pop("cart", None)
    return f"Order #{order_id} placed! Pay at the counter. <a href='/'>Back to menu</a>"

NEXT_STATUS = {"placed": "preparing", "preparing": "ready", "ready": "collected"}

@app.route("/staff")
def staff():
    if session.get("role") != "staff":
        return "Staff only", 403
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        "SELECT o.id, o.status, u.name, "
        "GROUP_CONCAT(CONCAT(m.name, ' x ', oi.quantity) SEPARATOR ', ') AS items "
        "FROM orders o "
        "JOIN users u ON u.id = o.user_id "
        "JOIN order_items oi ON oi.order_id = o.id "
        "JOIN menu_items m ON m.id = oi.item_id "
        "WHERE o.status <> 'collected' "
        "GROUP BY o.id, o.status, u.name ORDER BY o.id")
    orders = cur.fetchall()
    db.close()
    return render_template("staff.html", orders=orders, next_status=NEXT_STATUS)

@app.route("/staff/advance/<int:order_id>", methods=["POST"])
def advance(order_id):
    if session.get("role") != "staff":
        return "Staff only", 403
    current = request.form.get("current")
    if current in NEXT_STATUS:
        db = get_db()
        cur = db.cursor()
        cur.execute("UPDATE orders SET status = %s WHERE id = %s AND status = %s",
                    (NEXT_STATUS[current], order_id, current))
        db.commit()
        db.close()
    return redirect("/staff")

@app.route("/my-orders")
def my_orders():
    if "user_id" not in session:
        return redirect("/login")
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        "SELECT o.id, o.status, SUM(oi.quantity * oi.unit_price) AS total "
        "FROM orders o "
        "JOIN order_items oi ON oi.order_id = o.id "
        "WHERE o.user_id = %s "
        "GROUP BY o.id, o.status ORDER BY o.id DESC",
        (session["user_id"],))
    orders = cur.fetchall()
    db.close()
    return render_template("my_orders.html", orders=orders)

if __name__=="__main__":
    app.run(debug=True)
