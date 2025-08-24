# Clone 007 - E-commerce API

Django REST Framework based e-commerce API.

## Setup

1. Clone the repository
2. Create virtual environment: `python -m venv venv`
3. Activate venv: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and configure your environment variables
6. Run migrations: `python manage.py migrate`
7. Create superuser: `python manage.py createsuperuser`
8. Run server: `python manage.py runserver`

## Environment Variables

- `DEBUG`: Debug mode (True/False)
- `SECRET_KEY`: Django secret key
- `DB_NAME`: Database name
- `DB_USER`: Database user
- `DB_PASSWORD`: Database password
- `DB_HOST`: Database host
- `DB_PORT`: Database port

## Deployment on Render

1. Fork this repository
2. Connect your GitHub account to Render
3. Create new Web Service on Render
4. Connect your repository
5. Set build command: `./build.sh`
6. Set start command: `gunicorn clone_007.wsgi:application`
7. Add environment variables in Render dashboard

## API Documentation

After running the server, access:
- Swagger UI: `/swagger/`
- ReDoc: `/redoc/`
- Admin panel: `/admin/`