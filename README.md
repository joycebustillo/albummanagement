# Photo Album Manager (Django)

This project is a production-ready Photo Album Management application built with Django and Cloudinary for media storage. It uses Class-Based Views (CBVs), enforces role-based access for album/photo management, and is designed to be deployed to Render with PostgreSQL.

Quick links
- Live URL: (deployed app URL after Render deploy)
- Repository: (your GitHub repo link)

Environment variables (required)
- `SECRET_KEY` — Django secret key
- `DEBUG` — `True`/`False`
- `ALLOWED_HOSTS` — comma separated hosts
- `DATABASE_URL` — Render Postgres URL
- `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`

Local setup
1. Create a virtualenv and install requirements:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and fill values.
3. Run migrations and create a superuser:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
python manage.py runserver
```

Deploying to Render (summary)
1. Create a new Web Service on Render, connect your GitHub repository.
2. Set the build command: `pip install -r requirements.txt`
3. Set the start command: `gunicorn albummanagement.wsgi --log-file -`
4. Add environment variables listed above in the Render dashboard (do NOT commit them).
5. Provision a PostgreSQL database on Render and set `DATABASE_URL` to the provided value.
6. Deploy; after deploy run migrations via the shell: `python manage.py migrate` and `python manage.py collectstatic --noinput`.

Security notes
- All secrets must be configured in Render environment variables.
- Cloudinary is used as the default media storage in production; local media is not used for production storage.

Contact
- If you want, I can finish wiring album UI and add user registration flows.
