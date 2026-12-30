import os
import mysql.connector
from dotenv import load_dotenv
from flask import Flask,render_template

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
if __name__=="__main__":
    app.run(debug=True)
