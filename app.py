# =============================================================================
# app.py — Application Entry Point & Factory
# LegalDoc Archive — University Project
#
# Responsibilities:
#   • Create and configure the Flask app instance
#   • Initialise Flask-SQLAlchemy with the SQLite database
#   • Register the 'main' Blueprint from routes.py
#   • Seed the database with demo data on first run
# =============================================================================

import os
from flask import Flask
from models import db, User, Category, Document
from routes import main                          # Blueprint with all 7 routes


def create_app() -> Flask:
    """
    Application Factory Pattern.
    Returns a fully configured Flask application instance.
    Using a factory function makes the app easier to test and extend.
    """
    app = Flask(__name__)

    # ── Configuration ─────────────────────────────────────────────────────────
    app.config["SECRET_KEY"]             = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-prod")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///legaldoc.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "uploads")
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024   # 16 MB upload limit

    # ── Extensions ────────────────────────────────────────────────────────────
    db.init_app(app)          # Bind SQLAlchemy to this app instance

    # ── Blueprints ────────────────────────────────────────────────────────────
    app.register_blueprint(main)

    # ── Database Initialisation ───────────────────────────────────────────────
    with app.app_context():
        db.create_all()       # Create tables if they don't already exist
        _seed_demo_data()     # Populate with sample data on first run

    return app


def _seed_demo_data() -> None:
    """
    Insert minimal seed data so the app is immediately usable after first run.
    Checks for existing records to avoid duplicates on subsequent restarts.
    """
    # ── Demo User ──────────────────────────────────────────────────────────────
    if not User.query.first():
        demo_user = User(
            username="admin",
            email="admin@legaldoc.edu",
            password="hashed_password_placeholder",   # use werkzeug.security in production
        )
        db.session.add(demo_user)
        db.session.flush()    # obtain user.id before committing

    # ── Legal Categories ──────────────────────────────────────────────────────
    if not Category.query.first():
        seed_categories = [
            Category(name="Criminal Law",
                     description="Cases, statutes, and documents relating to criminal offences and prosecutions."),
            Category(name="Civil Law",
                     description="Contracts, torts, property disputes, and non-criminal legal matters."),
            Category(name="Constitutional Law",
                     description="Interpretation of constitutional provisions, rights, and government powers."),
            Category(name="International Law",
                     description="Treaties, conventions, and cross-border legal instruments."),
            Category(name="Corporate Law",
                     description="Business entities, mergers, securities regulation, and commercial agreements."),
        ]
        db.session.add_all(seed_categories)
        db.session.flush()

    # ── Sample Documents ──────────────────────────────────────────────────────
    if not Document.query.first():
        user = User.query.first()
        cat_criminal = Category.query.filter_by(name="Criminal Law").first()
        cat_civil    = Category.query.filter_by(name="Civil Law").first()
        cat_const    = Category.query.filter_by(name="Constitutional Law").first()

        sample_docs = [
            Document(
                title="Miranda v. Arizona — Case Brief",
                summary="Landmark Supreme Court decision establishing that detained suspects must be informed of their rights prior to interrogation. Forms the basis of the 'Miranda Warning' doctrine.",
                file_path=None,
                user_id=user.id,
                category_id=cat_criminal.id,
            ),
            Document(
                title="Model Contract for Lease Agreements",
                summary="Standard template for residential lease agreements covering rent, deposit, maintenance obligations, and termination clauses. Compliant with local housing regulations.",
                file_path=None,
                user_id=user.id,
                category_id=cat_civil.id,
            ),
            Document(
                title="First Amendment — Freedom of Speech Analysis",
                summary="Comprehensive analysis of First Amendment jurisprudence including the Brandenburg test, unprotected categories of speech, and recent circuit court interpretations.",
                file_path=None,
                user_id=user.id,
                category_id=cat_const.id,
            ),
        ]
        db.session.add_all(sample_docs)

    db.session.commit()


# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(debug=True, host="0.0.0.0", port=5000)
