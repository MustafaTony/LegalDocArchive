# ⚖️ LegalDoc Archive

**A Flask-based Document Management System for Legal Archives**
University Software Engineering Project

---

## 📋 Table of Contents

1. [Project Overview](#-project-overview)
2. [Project Structure](#-project-structure)
3. [Technology Stack](#-technology-stack)
4. [ERD & Data Model](#-erd--data-model)
5. [Dataflow Logic](#-dataflow-logic)
6. [API Endpoints](#-api-endpoints)
7. [How to Run](#-how-to-run)
8. [Docker Deployment](#-docker-deployment)
9. [Design Decisions](#-design-decisions)

---

## 📖 Project Overview

**LegalDoc Archive** is a web-based document management system built with the Flask microframework. It allows users to upload, organise, search, and manage legal documents across defined legal categories (Criminal Law, Civil Law, Constitutional Law, etc.).

The project follows the **MVC (Model-View-Controller)** pattern using Flask's Blueprint system to separate concerns across three layers:

| Layer | File | Responsibility |
|-------|------|----------------|
| **Model** | `models.py` | SQLAlchemy ORM — defines database schema |
| **View** | `templates/*.html` | Jinja2 HTML templates — renders the UI |
| **Controller** | `routes.py` | Flask Blueprint — handles HTTP logic |

---

## 🗂️ Project Structure

```
legaldoc_archive/
│
├── app.py                   # Application factory — creates & configures Flask app
├── models.py                # ORM Models: User, Category, Document
├── routes.py                # Blueprint with all 7 route handlers
├── requirements.txt         # Python package dependencies
├── Dockerfile               # Container definition for Docker deployment
│
├── templates/               # Jinja2 HTML templates (View layer)
│   ├── base.html            # Master layout (sidebar, topbar, flash messages)
│   ├── index.html           # Dashboard — lists all documents
│   ├── upload.html          # Upload form
│   ├── document_detail.html # View a single document's full details
│   ├── edit_document.html   # Edit form (pre-filled)
│   ├── categories.html      # Category grid
│   └── search_results.html  # Search form + results table
│
└── static/
    └── uploads/             # Uploaded files are saved here at runtime
```

---

## 🛠️ Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.11+ |
| Web Framework | Flask | 3.0.3 |
| ORM | Flask-SQLAlchemy | 3.1.1 |
| Database | SQLite | (built-in) |
| UI Framework | Bootstrap | 5.3.2 |
| Icons | Bootstrap Icons | 1.11.3 |
| Typography | Playfair Display + Source Sans 3 | Google Fonts |
| Containerisation | Docker | — |

---

## 🗃️ ERD & Data Model

### Entity-Relationship Diagram

```
┌─────────────┐          ┌──────────────────┐          ┌──────────────┐
│    User     │          │     Document     │          │   Category   │
├─────────────┤          ├──────────────────┤          ├──────────────┤
│ PK  id      │──────┐   │ PK  id           │   ┌──────│ PK  id       │
│     username│      └──▶│ FK  user_id      │   │      │     name     │
│     email   │          │ FK  category_id  │◀──┘      │     description│
│     password│          │     title        │          └──────────────┘
└─────────────┘          │     summary      │
                         │     file_path    │
                         │     upload_date  │
                         └──────────────────┘
```

### Relationships

- **User → Document**: One-to-Many. A single user can upload many documents; each document belongs to exactly one user (`user_id` foreign key).
- **Category → Document**: One-to-Many. A category groups many documents; each document is assigned to exactly one category (`category_id` foreign key).

### Table Definitions

**`user`**
| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO-INCREMENT |
| username | VARCHAR(80) | NOT NULL, UNIQUE |
| email | VARCHAR(120) | NOT NULL, UNIQUE |
| password | VARCHAR(200) | NOT NULL |

**`category`**
| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO-INCREMENT |
| name | VARCHAR(100) | NOT NULL, UNIQUE |
| description | TEXT | NULLABLE |

**`document`**
| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO-INCREMENT |
| title | VARCHAR(200) | NOT NULL |
| summary | TEXT | NULLABLE |
| file_path | VARCHAR(300) | NULLABLE |
| upload_date | DATETIME | DEFAULT = UTC now |
| user_id | INTEGER | FK → user.id, NOT NULL |
| category_id | INTEGER | FK → category.id, NOT NULL |

---

## 🔄 Dataflow Logic

### Upload Flow

```
Browser                     Flask (routes.py)            Database (models.py)
  │                               │                             │
  │── POST /upload ──────────────▶│                             │
  │   (form data + file)          │── Validate form ────────────│
  │                               │── secure_filename()         │
  │                               │── file.save() to /uploads/  │
  │                               │── Document() ORM object ───▶│
  │                               │                    db.commit()
  │◀── redirect(/) ───────────────│                             │
```

### Search Flow

```
Browser                     Flask (routes.py)            Database
  │                               │                         │
  │── GET /search?q=miranda ─────▶│                         │
  │                               │── Document.query        │
  │                               │   .filter(ILIKE %q%) ──▶│
  │                               │                  results │
  │◀── search_results.html ───────│                         │
```

### Request Lifecycle (all routes)

```
1. HTTP Request arrives at Flask
2. URL router matches endpoint in routes.py (Blueprint 'main')
3. Route handler queries the DB via SQLAlchemy ORM
4. ORM translates Python objects ↔ SQL ↔ SQLite file
5. Data passed to Jinja2 template via render_template()
6. HTML response sent to browser
```

---

## 🔗 API Endpoints

| # | Method | URL | Description |
|---|--------|-----|-------------|
| 1 | GET | `/` | Dashboard — all documents |
| 2 | GET/POST | `/upload` | Upload a new document |
| 3 | GET | `/document/<id>` | View document details |
| 4 | GET/POST | `/document/<id>/edit` | Edit a document |
| 5 | POST | `/document/<id>/delete` | Delete a document |
| 6 | GET | `/categories` | Browse all categories |
| 7 | GET | `/search?q=<keyword>&category_id=<id>` | Search documents |

---

## 🚀 How to Run

### Prerequisites

- Python 3.11 or higher
- pip

### Steps

```bash
# 1. Clone or extract the project
cd legaldoc_archive

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

The app will be available at **http://localhost:5000**

On first run, the database (`legaldoc.db`) is created automatically, and seed data (1 demo user, 5 categories, 3 sample documents) is inserted.

---

## 🐳 Docker Deployment

```bash
# Build the Docker image
docker build -t legaldoc-archive .

# Run the container
docker run -p 5000:5000 legaldoc-archive

# Run with persistent database (bind mount)
docker run -p 5000:5000 \
  -v $(pwd)/data:/app/instance \
  legaldoc-archive
```

The app will be available at **http://localhost:5000**

---

## 🏗️ Design Decisions

### Why the Application Factory Pattern?
`create_app()` in `app.py` creates the Flask instance inside a function rather than at module level. This enables proper testing (multiple app instances with different configs), avoids circular imports, and is the Flask-recommended approach for scalable projects.

### Why Blueprints?
The `main` Blueprint in `routes.py` decouples routing from application setup. In a larger project, you would have multiple Blueprints (`auth`, `admin`, `api`), each in its own file.

### Why SQLite?
Appropriate for a university project — zero configuration, file-based, ships with Python. For production, swap the `SQLALCHEMY_DATABASE_URI` to PostgreSQL without changing any ORM code.

### Security Note
Passwords are stored as plaintext placeholders in this demo. A production system must use `werkzeug.security.generate_password_hash` / `check_password_hash`. The `SECRET_KEY` must also be set from an environment variable, not hardcoded.

---

*LegalDoc Archive — University Software Engineering Project*
