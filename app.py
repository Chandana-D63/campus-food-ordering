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
if __name__=="__main__":
    app.run(debug=True)
