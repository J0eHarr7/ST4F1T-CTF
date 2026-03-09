import os
import hmac
import hashlib
import base64
import subprocess
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

# Weak secret for HMAC (CTF purpose)
SECRET = os.getenv("PKI_SIGNING_KEY", "key1")

FLAG_PATH = "flag.txt"

# --------------------
# Crypto Functions
# --------------------
def init_ca():
    if not os.path.exists("ca"):
        os.mkdir("ca")

    if not os.path.exists("ca/rootCA.key"):
        subprocess.run([
            "openssl", "genrsa",
            "-out", "ca/rootCA.key", "2048"
        ])

        subprocess.run([
            "openssl", "req", "-x509",
            "-new", "-nodes",
            "-key", "ca/rootCA.key",
            "-sha256",
            "-days", "365",
            "-subj", "/CN=EnterpriseRootCA",
            "-out", "ca/rootCA.pem"
        ])

init_ca()

def sign_message(message: str) -> str:
    return hmac.new(
        SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

def verify_signature(message: str, signature: str) -> bool:
    expected = sign_message(message)
    return hmac.compare_digest(expected, signature)


# --------------------
# Routes
# --------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate-cert", methods=["GET", "POST"])
def generate_cert():
    cert = None
    if request.method == "POST":
        common_name = request.form.get("common_name")
        fake_cert = f"""
-----BEGIN CERTIFICATE-----
MIIFAKECERTIFICATEFOR{common_name}
SIGNED-BY-INTERNAL-CA
-----END CERTIFICATE-----
"""
        cert = fake_cert
    return render_template("generate_cert.html", cert=cert)


@app.route("/hash", methods=["GET", "POST"])
def hash_page():
    result = None
    if request.method == "POST":
        data = request.form.get("data")
        result = hashlib.sha256(data.encode()).hexdigest()
    return render_template("hash.html", result=result)


@app.route("/encode", methods=["GET", "POST"])
def encode_page():
    result = None
    if request.method == "POST":
        data = request.form.get("data")
        result = base64.b64encode(data.encode()).decode()
    return render_template("encode.html", result=result)


@app.route("/reviews")
def reviews():
    import json
    with open("reviews.json") as f:
        data = json.load(f)
    return render_template("reviews.html", reviews=data)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    output = None
    error = None

    if request.method == "POST":
        command = request.form.get("command")
        signature = request.form.get("signature")

        if not verify_signature(command, signature):
            error = "Invalid signature."
        else:
            if command.strip() == "cat /flag.txt":
                try:
                    output = subprocess.check_output(
                        ["cat", FLAG_PATH],
                        text=True
                    )
                except:
                    error = "Execution failed."
            else:
                error = "Only diagnostic command allowed."

    return render_template("contact.html", output=output, error=error)

@app.route("/chain")
def chain():
    with open("ca/rootCA.pem") as f:
        root_cert = f.read()

    return render_template("chain.html", root_cert=root_cert)

@app.route("/upload-pem", methods=["GET", "POST"])
def upload_pem():
    output = None
    error = None

    if request.method == "POST":
        file = request.files.get("pemfile")

        if not file or file.filename == "":
            error = "No file uploaded."
            return render_template("upload_pem.html", output=None, error=error)

        pem_path = os.path.join("uploads", file.filename)

        try:
            file.save(pem_path)

            result = subprocess.run(
                ["openssl", "x509", "-in", pem_path, "-text", "-noout"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )

            output = result.stdout

        except subprocess.CalledProcessError:
            error = "Invalid PEM certificate file."
        except Exception:
            error = "Unexpected server error."

    return render_template("upload_pem.html", output=output, error=error)

@app.route("/csr", methods=["GET", "POST"])
def csr_sign():
    signed_cert = None
    error = None

    if request.method == "POST":
        file = request.files.get("csrfile")

        if not file or file.filename == "":
            error = "No file uploaded."
            return render_template("csr.html", signed_cert=None, error=error)

        csr_path = os.path.join("uploads", file.filename)
        cert_path = csr_path + ".crt"

        try:
            file.save(csr_path)

            # Validate CSR first
            subprocess.run(
                ["openssl", "req", "-in", csr_path, "-noout", "-verify"],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # Sign CSR
            subprocess.run(
                [
                    "openssl", "x509",
                    "-req",
                    "-in", csr_path,
                    "-CA", "ca/rootCA.pem",
                    "-CAkey", "ca/rootCA.key",
                    "-CAcreateserial",
                    "-out", cert_path,
                    "-days", "365",
                    "-sha256"
                ],
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if os.path.exists(cert_path):
                with open(cert_path) as f:
                    signed_cert = f.read()
            else:
                error = "Certificate generation failed."

        except subprocess.CalledProcessError as e:
            error = "Invalid CSR file."
        except Exception:
            error = "Unexpected server error."

    return render_template("csr.html", signed_cert=signed_cert, error=error)

@app.route("/crl")
def crl():
    revoked = [
        "Serial: 01AB23CD - Reason: Key Compromise",
        "Serial: 98FF12AC - Reason: CA Policy Violation"
    ]
    return render_template("crl.html", revoked=revoked)

@app.route("/admin")
def admin():
    token = request.args.get("token")

    if token == "debug":
        with open("ca/rootCA.key") as f:
            key = f.read()
        return render_template("admin.html", key=key)

    return "Unauthorized"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000)