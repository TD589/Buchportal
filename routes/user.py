from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from models import db, User
import os

user_bp = Blueprint('user', __name__, template_folder='../templates')

UPLOAD_FOLDER = '/var/www/buchportal/static/profile_images'

@user_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        new_name = request.form.get("name")
        pw1 = request.form.get("password")
        pw2 = request.form.get("password_confirm")
        image = request.files.get("profile_image")

        if new_name:
            current_user.name = new_name

        if pw1 and pw2:
            if pw1 != pw2:
                flash("Passwörter stimmen nicht überein", "danger")
                return redirect(url_for("user.profile"))
            current_user.password_hash = generate_password_hash(pw1)

        if image:
            filename = secure_filename(image.filename)
            image_path = os.path.join(UPLOAD_FOLDER, filename)
            image.save(image_path)
            current_user.profile_image = filename

        db.session.commit()
        flash("Profil erfolgreich aktualisiert.", "success")

    return render_template("profile.html", user=current_user)
