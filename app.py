from flask import Flask, render_template, jsonify, redirect, request, session
import os
from sniffer import run_sniffer, stats

app = Flask(__name__)
app.secret_key = "secret123"

os.makedirs("logs", exist_ok=True)

# START IDS
run_sniffer()

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        session["user"] = request.form["username"]
        return redirect("/dashboard")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html")

@app.route("/api/detect")
def detect():
    return jsonify(stats["latest"])

@app.route("/api/stats")
def stats_api():
    return jsonify({
        "total": stats["total"],
        "attacks": stats["attacks"],
        "normal": stats["normal"]
    })

@app.route("/api/logs")
def logs():
    return jsonify({"logs": stats["logs"][-20:]})

if __name__ == "__main__":
    app.run(debug=True)