from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.scraper import scrape_case_data
from app.db import get_conn
import traceback

main = Blueprint("main", __name__)

@main.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        case_type = request.form.get("case_type")
        case_number = request.form.get("case_number")
        year = request.form.get("year")

        try:
            print("Form received:", case_type, case_number, year)
            data = scrape_case_data(case_type, case_number, year)
            print("Scraped:", data)

            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO case_metadata
                (case_number, petitioner, respondent, hearing_date, judgment_link)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                data["case_number"],
                data["petitioner"],
                data["respondent"],
                data["hearing_date"],
                data["orders"][0]["pdf_url"] if data["orders"] else None
            ))
            conn.commit()
            cur.close()
            conn.close()

            return render_template("results.html", data=data)

        except Exception as e:
            traceback.print_exc()
            flash(f"Error: {e}")
            return redirect(url_for("main.index"))

    return render_template("index.html")
