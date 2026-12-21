from bg_sysinfo import collect, render
from flask import Flask, Response

app = Flask(__name__)

# Distributions whose installed versions appear in the report
REPORTED_PACKAGES = ["flask", "werkzeug", "bg-sysinfo"]


@app.route("/")
def hello():
    body = "Hello, World!\n\n" + render(collect(REPORTED_PACKAGES)) + "\n"
    return Response(body, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
