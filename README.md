# The Working Record

Hamza Zohaib’s portfolio, served by Django.

```bash
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py runserver
```

Open http://127.0.0.1:8000

Contact notes are stored in SQLite. To read them in the admin:

```bash
.venv\Scripts\python manage.py createsuperuser
```

Then open http://127.0.0.1:8000/admin/

## Deploy

Vercel detects this Django app from `manage.py`. Railway, Render, and similar hosts can use the `Procfile`.

Set these on the host:

- `SECRET_KEY` — a long random string. Required when `DEBUG` is off.
- `DEBUG` — `False` on any public host. Vercel turns debug off on its own.
- `DATABASE_URL` — a Postgres URL (`postgres://...`) so edits, uploads, and contact notes survive. Vercel’s filesystem does not keep SQLite writes or uploaded files. Without this, the public pages still build, but changes made on the live site will not last.
- `ALLOWED_HOSTS` — your custom domain, if you add one. `.vercel.app` is already allowed.
- `CSRF_TRUSTED_ORIGINS` — `https://your-domain.com` when you use a custom domain.

On Vercel, add the Postgres integration, then deploy the Git repository. The build runs `python build.py`, which migrates and collects static files. Static files are served from the CDN.

On Railway or Render, the `Procfile` migrates, collects static files, and starts Gunicorn. Give that service a persistent disk if you stay on SQLite, or set `DATABASE_URL` to Postgres. Uploaded portraits and résumé PDFs are stored on the server disk under `media/`.
