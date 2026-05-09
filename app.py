from flask import Flask, request, render_template
from datetime import datetime
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )


def save_visitor(ip, user_agent):
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
    INSERT INTO visitors(ip, user_agent, visit_time)
    VALUES (%s, %s, %s)
    """

    cursor.execute(sql, (
        ip,
        user_agent,
        datetime.now()
    ))

    conn.commit()
    conn.close()


@app.route("/")
def home():
    ip = request.remote_addr
    user_agent = request.headers.get("User-Agent")

    save_visitor(ip, user_agent)

    return """
    <h1>Welcome</h1>
    <p>Sorry but not sorry, have a good day!</p>
    """


@app.route("/dashboard")
def dashboard():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM visitors
    ORDER BY id DESC
    """)

    visitors = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        visitors=visitors
    )


if __name__ == "__main__":
    app.run(debug=True)