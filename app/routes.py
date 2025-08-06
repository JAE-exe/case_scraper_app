from flask import Flask, render_template, request, redirect, url_for, flash
from .scraper import scrape_case_data


app = Flask(__name__)
app.secret_key = "your_secret_key_here"

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        case_type = request.form["case_type"]
        case_number = request.form["case_number"]
        year = request.form["year"]

        try:
            data = scrape_case_data(case_type, case_number, year)
            if "error" in data:
                flash(data["error"])
                return redirect(url_for("index"))
            return render_template("results.html", data=data)
        except Exception as e:
            import traceback
            traceback.print_exc()
            flash(f"Error: {e}")
            return redirect(url_for("index"))

    return render_template("index.html")
