from flask import Flask, request, jsonify, render_template
import csv, os
from collections import defaultdict

app = Flask(__name__)

FILE = "logs.csv"

# Create CSV
if not os.path.exists(FILE):
    with open(FILE, "w", newline="") as f:
        csv.writer(f).writerow(["dragon","tiger","winner"])

# Homepage
@app.route("/")
def home():
    return render_template("index.html")

# Save log
@app.route("/save-log", methods=["POST"])
def save():
    data = request.json
    with open(FILE, "a", newline="") as f:
        csv.writer(f).writerow([data["dragonCard"], data["tigerCard"], data["winner"]])
    return jsonify({"msg":"saved"})

# Get history
@app.route("/history")
def history():
    data=[]
    with open(FILE) as f:
        reader=csv.DictReader(f)
        for row in reader:
            data.append(row)
    return jsonify(data[-20:])  # last 20 entries

# AI Prediction
@app.route("/predict")
def predict():
    history=[]

    with open(FILE) as f:
        reader=csv.DictReader(f)
        for row in reader:
            history.append(row["winner"])

    if len(history)<5:
        return jsonify({"prediction":None})

    patterns=defaultdict(lambda:{"Dragon":0,"Tiger":0,"Tie":0})

    correct=0
    total=0

    # Train + evaluate
    for i in range(len(history)-2):
        key=(history[i],history[i+1])
        nxt=history[i+2]

        if key in patterns:
            pred=max(patterns[key], key=patterns[key].get)
            if pred == nxt:
                correct+=1
            total+=1

        patterns[key][nxt]+=1

    last=(history[-2],history[-1])

    if last not in patterns:
        return jsonify({"prediction":"Random","confidence":0,"accuracy":0,"tie_prob":0})

    result=patterns[last]
    total_count=sum(result.values())

    dragon_p = (result["Dragon"]/total_count)*100
    tiger_p = (result["Tiger"]/total_count)*100
    tie_p = (result["Tie"]/total_count)*100

    pred=max(result, key=result.get)
    conf=round(max(dragon_p, tiger_p, tie_p),2)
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