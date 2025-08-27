from flask import Blueprint, render_template
from flask_login import login_required, current_user

main_bp = Blueprint("main", __name__, template_folder="../templates")

@main_bp.route("/")
def home():
    return render_template("home.html")

@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user)

@main_bp.route("/test-notify")
@login_required
def test_notify():
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    return render_template("notify_test.html")
