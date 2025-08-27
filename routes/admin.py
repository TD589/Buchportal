from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import User, db, Book, BookVersion
from datetime import datetime
try:
    from firebase.firebase_push import send_push_notification
except ImportError:
    def send_push_notification(title, body):
        raise ImportError("Firebase not configured")
from werkzeug.security import generate_password_hash


admin_bp = Blueprint("admin", __name__, template_folder="../templates")

# Übersicht
@admin_bp.route("/users")
@login_required
def userlist():
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    page = request.args.get('page', 1, type=int)
    per_page = 20  # Anzahl Benutzer pro Seite
    users = User.query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template("admin_users.html", users=users)

#test_benachrichtigung
@admin_bp.route("/test-notify")
@login_required  # optional, falls geschützt
def test_notify():
    return render_template("notify_test.html")


# Benutzer löschen
@admin_bp.route("/users/delete/<int:user_id>", methods=["POST"])
@login_required
def delete_user(user_id):
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    user = User.query.get_or_404(user_id)
    if user.email == current_user.email:
        flash("Du kannst dich nicht selbst löschen.")
        return redirect(url_for("admin.userlist"))
    db.session.delete(user)
    db.session.commit()
    flash("Benutzer gelöscht.")
    return redirect(url_for("admin.userlist"))

# Benutzer anlegen (einfacher Admin-Formularweg)
@admin_bp.route("/users/create", methods=["GET", "POST"])
@login_required
def create_user():
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    if request.method == "POST":
        email = request.form["email"]
        pw = request.form["password"]
        role = request.form["role"]
        if User.query.filter_by(email=email).first():
            flash("E-Mail bereits vergeben.")
        else:
            hashed_pw = generate_password_hash(pw)
            user = User(email=email, password_hash=hashed_pw, role=role)
            db.session.add(user)
            db.session.commit()
            flash("Benutzer erstellt.")
        return redirect(url_for("admin.userlist"))
    return render_template("admin_create_user.html")

# Buch-Übersicht
@admin_bp.route("/books")
@login_required
def book_list():
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    page = request.args.get('page', 1, type=int)
    per_page = 15  # Anzahl Bücher pro Seite
    books = Book.query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template("admin_books.html", books=books)

# Buch erstellen
@admin_bp.route("/books/create", methods=["GET", "POST"])
@login_required
def create_book():
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        content = request.form["content"]
        book = Book(title=title, description=description, content=content)
        db.session.add(book)
        db.session.commit()
        flash("Buch erstellt.")
        return redirect(url_for("admin.book_list"))
    return render_template("admin_create_book.html")

# Buch bearbeiten
@admin_bp.route("/books/edit/<int:book_id>", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    book = Book.query.get_or_404(book_id)
    if request.method == "POST":
        book.backup_content = book.content  # Backup vor Überschreiben
        book.title = request.form["title"]
        book.description = request.form["description"]
        book.content = request.form["content"]

        # 🆕 Sicherheitskopie als Version
        new_version = BookVersion(book_id=book.id, content=book.content)
        db.session.add(new_version)


        db.session.commit()
        flash("Buch aktualisiert.")
        return redirect(url_for("admin.book_list"))
    return render_template("admin_edit_book.html", book=book)

# backup wiederherstellen
@admin_bp.route("/books/restore/<int:book_id>")
@login_required
def restore_backup(book_id):
    if current_user.role != "admin":
        return "Zugriff verweigert", 403

    book = Book.query.get_or_404(book_id)

    if book.backup_content:
        book.content = book.backup_content
        db.session.commit()
        flash("Letzte Sicherung wurde wiederhergestellt.")
    else:
        flash("Keine Sicherung vorhanden.")

    return redirect(url_for("admin.edit_book", book_id=book.id))

# Versionen einsehen
@admin_bp.route("/books/versions/<int:book_id>")
@login_required
def book_versions(book_id):
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    book = Book.query.get_or_404(book_id)
    page = request.args.get('page', 1, type=int)
    per_page = 10  # Anzahl Versionen pro Seite
    versions = BookVersion.query.filter_by(book_id=book_id).order_by(
        BookVersion.id.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    return render_template("admin_book_versions.html", book=book, versions=versions)

# Vesionen wiederherstellen
@admin_bp.route("/books/restore/<int:version_id>")
@login_required
def restore_version(version_id):
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    version = BookVersion.query.get_or_404(version_id)
    book = version.book
    book.content = version.content
    book.formatted_content = version.content
    db.session.commit()
    flash("Version erfolgreich wiederhergestellt.")
    return redirect(url_for("admin.book_list"))


# Buch löschen
@admin_bp.route("/books/delete/<int:book_id>", methods=["POST"])
@login_required
def delete_book(book_id):
    if current_user.role != "admin":
        return "Zugriff verweigert", 403
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    flash("Buch gelöscht.")
    return redirect(url_for("admin.book_list"))

# Push-Logik
@admin_bp.route('/admin/push', methods=['GET', 'POST'])
@login_required
def send_push():
    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        try:
            response = send_push_notification(title, body)
            flash(f"Push gesendet: {response}", "success")
        except ImportError:
            flash("Firebase Push-Service nicht verfügbar", "warning")
        except Exception as e:
            flash(f"Fehler beim Senden: {str(e)}", "danger")
        return redirect(url_for('admin.send_push'))

    return render_template('admin_send_push.html', user=current_user)
