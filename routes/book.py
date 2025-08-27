from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, Book, Comment
from datetime import datetime
from models import BookVersion

book_bp = Blueprint("book", __name__, template_folder="../templates")

@book_bp.route("/books")
@login_required
def book_list():
    page = request.args.get('page', 1, type=int)
    per_page = 12  # Anzahl Bücher pro Seite
    books = Book.query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template("book_list.html", books=books)

@book_bp.route("/books/<int:book_id>", methods=["GET", "POST"])
@login_required
def book_detail(book_id):
    book = Book.query.get_or_404(book_id)
    if request.method == "POST":
        content = request.form["content"]
        comment = Comment(content=content, user_id=current_user.id, book_id=book.id)
        db.session.add(comment)
        db.session.commit()
        flash("Kommentar gespeichert.")
        return redirect(url_for("book.book_detail", book_id=book_id))
    return render_template("book_detail.html", book=book)

@book_bp.route("/books/mark/<int:book_id>", methods=["GET", "POST"])
@login_required
def book_mark(book_id):
    book = Book.query.get_or_404(book_id)
    if request.method == "POST":
        new_content = request.form["content"]

        # ⚠️ Wenn keine Änderung -> nichts speichern
        if new_content.strip() != (book.formatted_content or book.content or "").strip():
            # ⛑️ Sicherheitskopie speichern
            version = BookVersion(book_id=book.id, content=new_content)
            db.session.add(version)

            # 💾 neuen Inhalt in Buch schreiben
            book.formatted_content = new_content
            db.session.commit()
            flash("Markierte Version gespeichert.")
        else:
            flash("Keine Änderung erkannt.")

        return redirect(url_for("book.book_detail", book_id=book.id))

    # 📤 Immer originalen Text anzeigen
    initial_content = book.content
    return render_template("book_mark.html", book=book, initial_content=initial_content)

from flask import jsonify
from models import ReadingProgress

# Lesefortschritt speichern
@book_bp.route("/books/progress/<int:book_id>", methods=["POST"])
@login_required
def save_progress(book_id):
    scroll = request.json.get("scroll", 0)
    entry = ReadingProgress.query.filter_by(user_id=current_user.id, book_id=book_id).first()
    if not entry:
        entry = ReadingProgress(user_id=current_user.id, book_id=book_id)
        db.session.add(entry)
    entry.scroll = scroll
    db.session.commit()
    return "", 204

# Lesefortschritt abrufen
@book_bp.route("/books/progress/<int:book_id>", methods=["GET"])
@login_required
def get_progress(book_id):
    entry = ReadingProgress.query.filter_by(user_id=current_user.id, book_id=book_id).first()
    scroll = entry.scroll if entry else 0
    return jsonify({"scroll": scroll})
