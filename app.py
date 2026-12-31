import os
import mysql.connector
from dotenv import load_dotenv
from flask import Flask, render_template, request
from werkzeug.security import generate_password_hash

load_dotenv()
app=Flask(__name__)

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
    cur.execute("SELECT name,price FROM menu_items WHERE is_available=TRUE")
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
if __name__=="__main__":
    app.run(debug=True)
