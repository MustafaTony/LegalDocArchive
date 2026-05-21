# =============================================================================
# models.py — Database Models (ORM Layer)
# LegalDoc Archive — University Project
# Defines the three core database tables using Flask-SQLAlchemy
# =============================================================================

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# Single shared SQLAlchemy instance, imported by app.py and routes.py
db = SQLAlchemy()


# -----------------------------------------------------------------------------
# User Model
# Represents a registered user who can upload and manage legal documents.
# -----------------------------------------------------------------------------
class User(db.Model):
    __tablename__ = "user"

    id       = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80),  nullable=False, unique=True)
    email    = db.Column(db.String(120), nullable=False, unique=True)
    password = db.Column(db.String(200), nullable=False)          # store hashed passwords in production

    # One-to-many: a user may upload many documents
    documents = db.relationship("Document", backref="uploader", lazy=True)

    def __repr__(self):
        return f"<User {self.username}>"


# -----------------------------------------------------------------------------
# Category Model
# Groups documents by legal domain (e.g., Criminal Law, Civil Law, etc.)
# -----------------------------------------------------------------------------
class Category(db.Model):
    __tablename__ = "category"

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)

    # One-to-many: a category may contain many documents
    documents = db.relationship("Document", backref="category", lazy=True)

    def __repr__(self):
        return f"<Category {self.name}>"


# -----------------------------------------------------------------------------
# Document Model
# The central entity — represents an archived legal document.
# Linked to both User (uploader) and Category (legal domain).
# -----------------------------------------------------------------------------
class Document(db.Model):
    __tablename__ = "document"

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(200), nullable=False)
    summary     = db.Column(db.Text,        nullable=True)
    file_path   = db.Column(db.String(300), nullable=True)         # relative path inside /static/uploads/
    upload_date = db.Column(db.DateTime,    default=datetime.utcnow)

    # Foreign keys — link to User and Category tables
    user_id     = db.Column(db.Integer, db.ForeignKey("user.id"),     nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)

    def __repr__(self):
        return f"<Document {self.title}>"
