from flask import Flask, render_template

from data.profile import PROFILE

# Azure's gunicorn startup command loads this object: gunicorn app:app
app = Flask(__name__)


@app.context_processor
def inject_profile():
    return {"profile": PROFILE}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/projects")
def projects():
    return render_template("projects.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/health")
def health():
    return {"status": "ok"}


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
