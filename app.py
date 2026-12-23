import os
from contextlib import closing
from datetime import date

import psycopg2
from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
DATABASE_URL = os.environ["DATABASE_URL"]

ROOMS = {
    "101": "Standard Room",
    "102": "Standard Room",
    "201": "Deluxe Room",
    "202": "Deluxe Room",
}


def get_bookings():
    """Read bookings from PostgreSQL, without displaying phone numbers."""
    with closing(psycopg2.connect(DATABASE_URL)) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    'SELECT check_in_date, check_out_date, booker_name, booked_rooms '
                    'FROM "BookOrder" ORDER BY check_in_date, check_out_date, booker_name'
                )
                return cur.fetchall()


@app.route("/")
def index():
    try:
        bookings = get_bookings()
    except psycopg2.Error:
        app.logger.exception("Unable to read bookings")
        return render_template(
            "index.html", bookings=[], rooms=ROOMS,
            db_error="The booking database is temporarily unavailable."
        ), 503

    return render_template("index.html", bookings=bookings, rooms=ROOMS)


@app.route("/book", methods=["POST"])
def book():
    f = request.form
    name = f.get("name", "").strip()
    phone = f.get("phone", "").strip()
    room = f.get("room", "").strip()

    # Validate form data before writing it to PostgreSQL.
    try:
        check_in = date.fromisoformat(f.get("check_in", ""))
        check_out = date.fromisoformat(f.get("check_out", ""))
    except ValueError:
        flash("Please enter valid check-in and check-out dates.", "error")
        return redirect(url_for("index"))

    if check_out <= check_in:
        flash("Check-out must be later than check-in.", "error")
        return redirect(url_for("index"))

    if not name or len(name) > 80 or not phone or len(phone) > 32 or room not in ROOMS:
        flash("Please enter a valid name, phone number and room.", "error")
        return redirect(url_for("index"))

    try:
        with closing(psycopg2.connect(DATABASE_URL)) as conn:
            with conn:
                with conn.cursor() as cur:
                    # Parameterized SQL avoids SQL injection; room goes into an array.
                    cur.execute(
                        'INSERT INTO "BookOrder" (check_in_date, check_out_date, '
                        'booker_name, booker_phone, booked_rooms) '
                        'VALUES (%s, %s, %s, %s, %s)',
                        (check_in, check_out, name, phone, [room])
                    )
                # The connection context commits automatically on success.
    except psycopg2.Error:
        app.logger.exception("Unable to save booking")
        flash("Unable to save your booking. Please try again later.", "error")
        return redirect(url_for("index"))

    flash("Booking saved successfully!", "success")
    return redirect(url_for("index"))
