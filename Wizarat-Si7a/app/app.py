import os
import requests
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

TIKA_URL = "http://tika:9998/tika"

# -------------------------
# Public Pages
# -------------------------

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/news")
def news():
    return render_template("news.html")

@app.route("/hospitals")
def hospitals():
    return render_template("hospitals.html")

@app.route("/campaigns")
def campaigns():
    return render_template("campaigns.html")

@app.route("/appointments")
def appointments():
    return render_template("appointments.html")

# -------------------------
# Vulnerable Upload Endpoint
# -------------------------

@app.route("/upload-report", methods=["GET", "POST"])
def upload_report():
    extracted_text = None
    error = None

    if request.method == "POST":
        file = request.files.get("report")

        if not file:
            error = "No file uploaded"
            return render_template("upload.html", error=error)

        try:
            print("hani sifto")
            response = requests.put(
                TIKA_URL,
                data=file.read(),
                headers={"Content-Type": "application/pdf"},
                timeout=10
            )

            print('extracted_text')
            extracted_text = response.text

        except Exception:
            error = "Document processing failed"

    return render_template("upload.html",
                           extracted_text=extracted_text,
                           error=error)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)