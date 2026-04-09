from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3
import datetime

app = Flask(__name__)
CORS(app)

DATABASE = "databaza.db"


def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bmi_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vyska_cm REAL NOT NULL,
            vaha_kg REAL NOT NULL,
            pohlavie TEXT NOT NULL,
            bmi REAL NOT NULL,
            kategoria TEXT NOT NULL,
            cas TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_bmi(vyska_cm, vaha_kg, pohlavie, bmi, kategoria):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cas = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO bmi_records (vyska_cm, vaha_kg, pohlavie, bmi, kategoria, cas)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (vyska_cm, vaha_kg, pohlavie, bmi, kategoria, cas))

    conn.commit()
    record_id = cursor.lastrowid
    conn.close()
    return record_id, cas


def get_all_bmi():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bmi_records ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.route("/")
def home():
    return render_template("frontend_a.html")


@app.route("/klient")
def klient():
    return render_template("frontend_b.html")


@app.route("/api/bmi")
def bmi_endpoint():
    vyska = request.args.get("vyska", type=float)
    vaha = request.args.get("vaha", type=float)
    pohlavie = request.args.get("pohlavie", "nezname")

    if vyska is None or vaha is None:
        return jsonify({"chyba": "Musíte zadať vyska a vaha!"}), 400

    if vyska <= 0 or vaha <= 0:
        return jsonify({"chyba": "Výška aj váha musia byť kladné čísla!"}), 400

    vyska_m = vyska / 100
    bmi = vaha / (vyska_m ** 2)
    bmi = round(bmi, 2)

    if bmi < 18.5:
        kategoria = "Podváha"
        farba = "warning"
    elif bmi < 25:
        kategoria = "Normálna váha"
        farba = "success"
    elif bmi < 30:
        kategoria = "Nadváha"
        farba = "warning"
    elif bmi < 35:
        kategoria = "Obezita I. stupňa"
        farba = "danger"
    elif bmi < 40:
        kategoria = "Obezita II. stupňa"
        farba = "danger"
    else:
        kategoria = "Obezita III. stupňa"
        farba = "danger"

    record_id, cas = save_bmi(vyska, vaha, pohlavie, bmi, kategoria)

    return jsonify({
        "id": record_id,
        "vyska_cm": vyska,
        "vaha_kg": vaha,
        "pohlavie": pohlavie,
        "bmi": bmi,
        "kategoria": kategoria,
        "farba": farba,
        "popis": f"BMI = {bmi} ({kategoria})",
        "cas": cas
    })


@app.route("/api/bmi/historia")
def bmi_historia():
    return jsonify(get_all_bmi())


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
