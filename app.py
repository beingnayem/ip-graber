from flask import Flask, request, render_template
from datetime import datetime
from zoneinfo import ZoneInfo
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

    bd_time = datetime.now(
        ZoneInfo("Asia/Dhaka")
    )

    sql = """
    INSERT INTO visitors(ip, user_agent, visit_time)
    VALUES (%s, %s, %s)
    """

    cursor.execute(sql, (
        ip,
        user_agent,
        bd_time
    ))

    conn.commit()
    conn.close()


@app.route("/")
def home():
    ip = request.headers.get(
            "X-Forwarded-For",
            request.remote_addr
        )
    user_agent = request.headers.get("User-Agent")

    save_visitor(ip, user_agent)

    return """
        <!DOCTYPE html>
        <html>

        <head>
            <title>Secure Analytics</title>

            <style>

                *{
                    margin:0;
                    padding:0;
                    box-sizing:border-box;
                    font-family:Arial;
                }

                body{
                    background:#0f172a;
                    color:white;
                }

                .hero{
                    height:100vh;
                    display:flex;
                    justify-content:center;
                    align-items:center;
                    flex-direction:column;
                    text-align:center;
                    padding:20px;
                }

                h1{
                    font-size:70px;
                    margin-bottom:20px;
                    background:linear-gradient(
                        90deg,
                        #38bdf8,
                        #818cf8
                    );

                    -webkit-background-clip:text;
                    -webkit-text-fill-color:transparent;
                }

                p{
                    font-size:22px;
                    max-width:700px;
                    color:#cbd5e1;
                    line-height:1.6;
                }

                .btn{
                    margin-top:40px;
                    padding:15px 35px;
                    background:#3b82f6;
                    border:none;
                    border-radius:12px;
                    color:white;
                    font-size:18px;
                    cursor:pointer;
                    transition:0.3s;
                    text-decoration:none;
                }

                .btn:hover{
                    background:#2563eb;
                    transform:translateY(-3px);
                }

                .glass{
                    position:absolute;
                    width:300px;
                    height:300px;
                    background:#3b82f6;
                    filter:blur(150px);
                    opacity:0.3;
                    border-radius:50%;
                }

                .glass2{
                    right:100px;
                    top:100px;
                }

                .glass1{
                    left:100px;
                    bottom:100px;
                }

            </style>

        </head>

        <body>

        <div class="glass glass1"></div>
        <div class="glass glass2"></div>

        <section class="hero">

        <h1>Welcome</h1>

        <p>Sorry but not sorry, have a good day!</p>

        </section>

        </body>
        </html>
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