import os
from datetime import date, datetime
from urllib.parse import urlparse

from flask import Flask, abort, redirect, render_template, request, url_for

import database as db

app = Flask(__name__)
app.config["DATABASE"] = os.environ.get(
    "DATABASE", os.path.join(app.root_path, "profiles.db")
)
app.teardown_appcontext(db.close_db)

with app.app_context():
    db.init_db()

GENDERS = ["Female", "Male", "Non-binary", "Prefer not to say"]
EDUCATION_LEVELS = [
    "High school",
    "Diploma",
    "Bachelor's degree",
    "Master's degree",
    "Doctorate",
    "Other",
]

LIMITS = {"name": 60, "bio": 280, "education_details": 200, "address": 200}


# ---------- helpers ----------

def is_valid_image_url(url: str) -> bool:
    try:
        parts = urlparse(url)
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def initials(name: str) -> str:
    letters = [word[0] for word in name.split() if word]
    return "".join(letters[:2]).upper() or "?"


def calculate_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def validate(form: dict):
    """Return (clean_data, errors). clean_data is ready for the database."""
    errors = {}

    for field, label in (("name", "a name"), ("bio", "a short bio"), ("address", "an address")):
        if not form[field]:
            errors[field] = f"Enter {label}."
        elif len(form[field]) > LIMITS[field]:
            errors[field] = f"Keep this under {LIMITS[field]} characters."

    if len(form["education_details"]) > LIMITS["education_details"]:
        errors["education_details"] = f"Keep this under {LIMITS['education_details']} characters."

    if form["image_url"] and not is_valid_image_url(form["image_url"]):
        errors["image_url"] = "Enter a link that starts with http:// or https://."

    # date of birth
    try:
        dob = datetime.strptime(form["date_of_birth"], "%Y-%m-%d").date()
        if dob > date.today():
            errors["date_of_birth"] = "Date of birth can't be in the future."
        elif calculate_age(dob) > 120:
            errors["date_of_birth"] = "Enter a valid date of birth."
    except ValueError:
        errors["date_of_birth"] = "Enter a date of birth."

    if form["gender"] not in GENDERS:
        errors["gender"] = "Choose an option."
    if form["education_level"] not in EDUCATION_LEVELS:
        errors["education_level"] = "Choose an education level."

    return dict(form), errors


@app.template_filter("pretty_date")
def pretty_date(value: str) -> str:
    return datetime.strptime(value, "%Y-%m-%d").strftime("%d %B %Y")


@app.template_filter("age")
def age_filter(value: str) -> int:
    return calculate_age(datetime.strptime(value, "%Y-%m-%d").date())


@app.template_filter("initials")
def initials_filter(value: str) -> str:
    return initials(value)


@app.context_processor
def inject_globals():
    return {"today": date.today().isoformat()}


# ---------- routes ----------

@app.get("/")
def new_profile():
    return render_template(
        "form.html", form={}, errors={},
        genders=GENDERS, levels=EDUCATION_LEVELS,
    )


@app.post("/")
def create_profile():
    form = {
        key: request.form.get(key, "").strip()
        for key in (
            "name", "bio", "image_url", "date_of_birth", "gender",
            "education_level", "education_details", "address",
        )
    }
    data, errors = validate(form)

    if errors:
        return render_template(
            "form.html", form=form, errors=errors,
            genders=GENDERS, levels=EDUCATION_LEVELS,
        ), 400

    profile_id = db.insert_profile(data)
    # Redirect after POST so refreshing the page doesn't resubmit the form
    return redirect(url_for("show_profile", profile_id=profile_id))


@app.get("/profile/<int:profile_id>")
def show_profile(profile_id):
    profile = db.get_profile(profile_id)
    if profile is None:
        abort(404)
    return render_template("profile.html", profile=profile)


@app.get("/profiles")
def all_profiles():
    return render_template("profiles.html", profiles=db.list_profiles())


@app.post("/profile/<int:profile_id>/delete")
def remove_profile(profile_id):
    db.delete_profile(profile_id)
    return redirect(url_for("all_profiles"))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
