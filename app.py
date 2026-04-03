from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import csv, os
from collections import defaultdict

app = Flask(__name__)
CORS(app)

FILE = "logs.csv"

# Create CSV if not exists
if not os.path.exists(FILE):
    with open(FILE, "w", newline="") as f:
        csv.writer(f).writerow(["dragon","tiger","winner"])

# Homepage
@app.route("/")
def home():
    return render_template("index.html")

# Save Data
@app.route("/save-log", methods=["POST"])
def save():
    data = request.json
    with open(FILE, "a", newline="") as f:
        csv.writer(f).writerow([data["dragonCard"], data["tigerCard"], data["winner"]])
    return jsonify({"msg": "saved"})

# AI Prediction
@app.route("/predict")
def predict():
    data = []
    with open(FILE) as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row["winner"])

    if len(data) < 5:
        return jsonify({"prediction": None})

    patterns = defaultdict(lambda: {"Dragon":0, "Tiger":0, "Tie":0})

    for i in range(len(data)-2):
        key = (data[i], data[i+1])
        nxt = data[i+2]
        patterns[key][nxt] += 1

    last = (data[-2], data[-1])

    if last not in patterns:
        return jsonify({"prediction": "Random", "confidence": 0})

    result = patterns[last]
    pred = max(result, key=result.get)
    conf = round(result[pred]/sum(result.values())*100, 2)

    return jsonify({"prediction": pred, "confidence": conf})

if __name__ == "__main__":
    app.run(debug=True)