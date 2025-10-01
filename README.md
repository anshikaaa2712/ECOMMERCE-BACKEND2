# E-Commerce Backend (Flask, SQLAlchemy, JWT)

This is a sample e-commerce backend project built with Python, Flask, Flask-SQLAlchemy and Flask-JWT-Extended.
It is configured to use **MySQL** via `DATABASE_URL` environment variable, but defaults to SQLite for quick local testing.

## Features
- User registration & login (JWT)
- Role-based access (admin/user)
- Product catalog (CRUD for admins)
- Shopping cart (per-user)
- Order processing with transactional behavior
- Dummy payment simulation
- PyTest test suite (unit + integration-style)

## Run locally (SQLite quick start)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=run.py
export FLASK_ENV=development
# Optional: set DATABASE_URL for MySQL, e.g. mysql+pymysql://user:pass@host:3306/dbname
flask run
```

## Run with MySQL using Docker Compose
(Requires Docker)
```bash
docker-compose up -d
# then set DATABASE_URL to mysql container (see docker-compose.yml), create database, and run the app
```

## Tests
```
pytest -q
```

