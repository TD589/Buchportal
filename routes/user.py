from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from models import db, User
import os

user_bp = Blueprint('user', __name__, template_folder='../templates')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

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

        if image and image.filename != '':
            if not allowed_file(image.filename):
                flash("Ungültiger Dateityp. Erlaubt: PNG, JPG, JPEG, GIF, WEBP", "danger")
                return redirect(url_for("user.profile"))
            
            # Check file size (Flask doesn't do this automatically)
            image.seek(0, os.SEEK_END)
            file_size = image.tell()
            image.seek(0)
            
            if file_size > MAX_FILE_SIZE:
                flash("Datei zu groß. Maximal 5MB erlaubt.", "danger")
                return redirect(url_for("user.profile"))
            
            try:
                filename = secure_filename(image.filename)
                # Add user ID to filename to prevent conflicts
                name, ext = os.path.splitext(filename)
                filename = f"{current_user.id}_{name}{ext}"
                image_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                
                # Ensure upload directory exists
                os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)
                
                image.save(image_path)
                current_user.profile_image = filename
            except OSError as e:
                flash(f"Fehler beim Speichern der Datei: {str(e)}", "danger")
                return redirect(url_for("user.profile"))
            except Exception as e:
                flash(f"Unerwarteter Fehler beim Upload: {str(e)}", "danger")
                return redirect(url_for("user.profile"))

        db.session.commit()
        flash("Profil erfolgreich aktualisiert.", "success")

    return render_template("profile.html", user=current_user)
