import os
import mysql.connector
from dotenv import load_dotenv
from flask import Flask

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
    cur=db.cursor()
    cur.execute("SELECT COUNT(*) FROM menu_items")
    count=cur.fetchone()[0]
    db.close()
    return f"menu items:{count}"
if __name__=="__main__":
    app.run(debug=True)
