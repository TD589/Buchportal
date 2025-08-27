# /var/www/buchportal/routes/auth.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User
from datetime import datetime
import re


auth_bp = Blueprint('auth', __name__, template_folder="../templates")

def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        pw = request.form["password"]
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, pw):
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            from flask import current_app
            current_app.logger.info(f'User {email} logged in successfully')
            return redirect(url_for("main.dashboard", _external=False))
        from flask import current_app
        current_app.logger.warning(f'Failed login attempt for {email}')
        flash("Login fehlgeschlagen.")
    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        pw1 = request.form["password"]
        pw2 = request.form["password_confirm"]

        if not is_valid_email(email):
            flash("Ungültige E-Mail-Adresse.", "danger")
            return redirect(url_for("auth.register"))

        if len(pw1) < 6:
            flash("Passwort muss mindestens 6 Zeichen lang sein.", "danger")
            return redirect(url_for("auth.register"))

        if pw1 != pw2:
            flash("Passwörter stimmen nicht überein.", "danger")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("E-Mail bereits registriert.", "danger")
            return redirect(url_for("auth.register"))

        password = generate_password_hash(pw1)
        role = request.form.get("role", "user")
        user = User(email=email, password_hash=password, role=role)
        db.session.add(user)
        db.session.commit()
        flash("Registrierung erfolgreich.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
