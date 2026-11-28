# Profile Card Generator

Flask + SQLite app. Users submit a profile form (POST); the backend validates it,
saves it to a database, and shows a formatted profile card.

## Structure

```
profile-card-generator/
├── app.py            # routes + validation
├── database.py       # SQLite connection and queries
├── schema.sql        # table definition
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── form.html
│   ├── profile.html
│   ├── profiles.html
│   └── 404.html
└── static/
    └── style.css
```

## Run

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. The database file `profiles.db` is created
automatically on first run.

## Routes

| Method | URL                       | What it does                       |
|--------|---------------------------|------------------------------------|
| GET    | /                         | Show the form                      |
| POST   | /                         | Validate, save, redirect to card   |
| GET    | /profile/<id>             | Show one profile card              |
| GET    | /profiles                 | List all saved profiles            |
| POST   | /profile/<id>/delete      | Delete a profile                   |
