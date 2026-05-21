# =============================================================================
# routes.py — Application Routes (Controller Layer)
# LegalDoc Archive — University Project
#
# Defines all 7 functional endpoints:
#   1. GET  /                    → Home page (lists all documents)
#   2. GET/POST /upload          → Upload a new document
#   3. GET  /document/<id>       → View document details
#   4. GET/POST /document/<id>/edit   → Edit a document
#   5. POST /document/<id>/delete     → Delete a document
#   6. GET  /categories          → List all categories
#   7. GET  /search              → Search documents by keyword
# =============================================================================

import os
from datetime import datetime
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, current_app,
    send_from_directory, abort
)
from werkzeug.utils import secure_filename

from models import db, Document, Category, User

# ─── Blueprint Registration ───────────────────────────────────────────────────
# All routes are grouped under a single Blueprint called 'main'.
# This Blueprint is registered in app.py.
main = Blueprint("main", __name__)

# Allowed file extensions for document uploads
ALLOWED_EXTENSIONS = {"pdf", "doc", "docx", "txt"}


def allowed_file(filename: str) -> bool:
    """Return True if the filename has a permitted extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ─── 1. Home Page ─────────────────────────────────────────────────────────────
@main.route("/")
def index():
    """
    Display the archive home page.
    Shows all documents ordered by upload date (newest first),
    along with summary statistics for the dashboard cards.
    """
    documents   = Document.query.order_by(Document.upload_date.desc()).all()
    categories  = Category.query.order_by(Category.name).all()
    total_docs  = Document.query.count()
    total_cats  = Category.query.count()
    total_users = User.query.count()

    return render_template(
        "index.html",
        documents=documents,
        categories=categories,
        total_docs=total_docs,
        total_cats=total_cats,
        total_users=total_users,
    )


# ─── 2. Upload Document ───────────────────────────────────────────────────────
@main.route("/upload", methods=["GET", "POST"])
def upload():
    """
    GET  → Render the upload form (pre-loads category list).
    POST → Validate form data, optionally save the uploaded file,
           persist a new Document record, then redirect to home.
    """
    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        title       = request.form.get("title", "").strip()
        summary     = request.form.get("summary", "").strip()
        category_id = request.form.get("category_id")
        file        = request.files.get("file")

        # ── Validation ────────────────────────────────────────────────────────
        if not title:
            flash("Document title is required.", "danger")
            return render_template("upload.html", categories=categories)

        if not category_id:
            flash("Please select a category.", "danger")
            return render_template("upload.html", categories=categories)

        # ── File Handling ─────────────────────────────────────────────────────
        file_path = None
        if file and file.filename:
            if not allowed_file(file.filename):
                flash("Invalid file type. Allowed: PDF, DOC, DOCX, TXT.", "danger")
                return render_template("upload.html", categories=categories)

            filename  = secure_filename(file.filename)
            upload_dir = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_dir, exist_ok=True)
            file.save(os.path.join(upload_dir, filename))
            file_path = filename   # store only the filename; full path reconstructed on retrieval

        # ── Persist to DB ──────────────────────────────────────────────────────
        # For this demo a default user (id=1) is the uploader.
        # In a full auth-enabled version this would come from session/JWT.
        demo_user = User.query.first()

        new_doc = Document(
            title=title,
            summary=summary,
            file_path=file_path,
            upload_date=datetime.utcnow(),
            user_id=demo_user.id,
            category_id=int(category_id),
        )
        db.session.add(new_doc)
        db.session.commit()

        flash(f'Document "{title}" uploaded successfully!', "success")
        return redirect(url_for("main.index"))

    return render_template("upload.html", categories=categories)


# ─── 3. View Document Details ─────────────────────────────────────────────────
@main.route("/document/<int:doc_id>")
def document_detail(doc_id):
    """
    Retrieve and display full details of a single document.
    Returns 404 automatically if the document does not exist.
    """
    document = Document.query.get_or_404(doc_id)
    return render_template("document_detail.html", document=document)

# ─── send_from_directory ───────────────────────────────────────────────────────
@main.route("/document/<int:doc_id>/file")
def serve_file(doc_id):
    document = Document.query.get_or_404(doc_id)

    if not document.file_path:
        abort(404)

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        document.file_path
    )


# ─── 4. Edit Document ─────────────────────────────────────────────────────────
@main.route("/document/<int:doc_id>/edit", methods=["GET", "POST"])
def edit_document(doc_id):
    """
    GET  → Pre-fill edit form with existing document data.
    POST → Apply validated changes to the document, commit, and redirect.
    """
    document   = Document.query.get_or_404(doc_id)
    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        title       = request.form.get("title", "").strip()
        summary     = request.form.get("summary", "").strip()
        category_id = request.form.get("category_id")

        if not title:
            flash("Document title is required.", "danger")
            return render_template("edit_document.html", document=document, categories=categories)

        document.title       = title
        document.summary     = summary
        document.category_id = int(category_id)

        # Optional: allow replacing the attached file
        file = request.files.get("file")
        if file and file.filename:
            if not allowed_file(file.filename):
                flash("Invalid file type. Allowed: PDF, DOC, DOCX, TXT.", "danger")
                return render_template("edit_document.html", document=document, categories=categories)

            filename  = secure_filename(file.filename)
            upload_dir = current_app.config["UPLOAD_FOLDER"]
            os.makedirs(upload_dir, exist_ok=True)
            file.save(os.path.join(upload_dir, filename))
            document.file_path = filename

        db.session.commit()
        flash(f'Document "{title}" updated successfully.', "success")
        return redirect(url_for("main.document_detail", doc_id=document.id))

    return render_template("edit_document.html", document=document, categories=categories)


# ─── 5. Delete Document ───────────────────────────────────────────────────────
@main.route("/document/<int:doc_id>/delete", methods=["POST"])
def delete_document(doc_id):
    """
    Delete a document by its primary key.
    Uses POST (via HTML form) to avoid accidental deletion via GET.
    Optionally removes the associated file from disk.
    """
    document = Document.query.get_or_404(doc_id)
    title    = document.title

    # Remove physical file if it exists on disk
    if document.file_path:
        full_path = os.path.join(current_app.config["UPLOAD_FOLDER"], document.file_path)
        if os.path.exists(full_path):
            os.remove(full_path)

    db.session.delete(document)
    db.session.commit()
    flash(f'Document "{title}" has been deleted.', "warning")
    return redirect(url_for("main.index"))


# ─── 6. List Categories ───────────────────────────────────────────────────────
@main.route("/categories")
def categories():
    """
    Display all document categories, each with a count of associated documents.
    """
    all_categories = Category.query.order_by(Category.name).all()
    return render_template("categories.html", categories=all_categories)


# ─── 7. Search ────────────────────────────────────────────────────────────────
@main.route("/search")
def search():
    """
    Full-text keyword search across document titles and summaries.
    Optionally filtered by category_id query parameter.
    Example: /search?q=criminal&category_id=2
    """
    query       = request.args.get("q", "").strip()
    category_id = request.args.get("category_id", "")
    categories  = Category.query.order_by(Category.name).all()

    results = []
    if query:
        # Build base filter: case-insensitive LIKE on title OR summary
        keyword = f"%{query}%"
        base_q  = Document.query.filter(
            db.or_(
                Document.title.ilike(keyword),
                Document.summary.ilike(keyword),
            )
        )
        # Apply optional category filter
        if category_id:
            base_q = base_q.filter(Document.category_id == int(category_id))

        results = base_q.order_by(Document.upload_date.desc()).all()

    return render_template(
        "search_results.html",
        results=results,
        query=query,
        categories=categories,
        selected_category=category_id,
    )
