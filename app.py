from flask import Flask, request, jsonify, render_template
import sqlite3
from collections import defaultdict

app = Flask(__name__)

DB = "data.db"

# ✅ Create database table
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dragon TEXT,
        tiger TEXT,
        winner TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

# ✅ Homepage
@app.route("/")
def home():
    return render_template("index.html")

# ✅ Save data
@app.route("/save-log", methods=["POST"])
def save():
    data = request.json

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO logs (dragon, tiger, winner) VALUES (?, ?, ?)",
              (data["dragonCard"], data["tigerCard"], data["winner"]))
    conn.commit()
    conn.close()

    return jsonify({"msg": "saved"})

# ✅ Get history
@app.route("/history")
def history():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT dragon, tiger, winner FROM logs ORDER BY id DESC LIMIT 20")
    rows = c.fetchall()
    conn.close()

    data = [{"dragon":r[0], "tiger":r[1], "winner":r[2]} for r in rows]
    return jsonify(data)

# ✅ AI Prediction
@app.route("/predict")
def predict():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT winner FROM logs")
    rows = c.fetchall()
    conn.close()

    history = [r[0] for r in rows]

    if len(history) < 5:
        return jsonify({"prediction": None})

    patterns = defaultdict(lambda: {"Dragon":0,"Tiger":0,"Tie":0})

    correct = 0
    total = 0

    for i in range(len(history)-2):
        key = (history[i], history[i+1])
        nxt = history[i+2]

        if key in patterns:
            pred = max(patterns[key], key=patterns[key].get)
            if pred == nxt:
                correct += 1
            total += 1

        patterns[key][nxt] += 1

    last = (history[-2], history[-1])

    if last not in patterns:
        return jsonify({
            "prediction":"Random",
            "confidence":0,
            "accuracy":0,
            "tie_prob":0,
            "dragon_prob":0,
            "tiger_prob":0
        })

    result = patterns[last]
    total_count = sum(result.values())

    dragon_p = (result["Dragon"]/total_count)*100
    tiger_p = (result["Tiger"]/total_count)*100
    tie_p = (result["Tie"]/total_count)*100

    pred = max(result, key=result.get)
    conf = round(max(dragon_p, tiger_p, tie_p),2)
    accuracy = round((correct/total)*100,2) if total>0 else 0

    return jsonify({
        "prediction":pred,
        "confidence":conf,
        "accuracy":accuracy,
        "tie_prob":round(tie_p,2),
        "dragon_prob":round(dragon_p,2),
        "tiger_prob":round(tiger_p,2)
    })

if __name__ == "__main__":
    app.run(debug=True)