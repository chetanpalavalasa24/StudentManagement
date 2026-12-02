# API project

This folder contains the Django REST API. It owns the department and student models, migrations, serializers and MySQL connection.

```bash
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver 8000
python manage.py test
```
Before migrating, create `student_management_db` using `sql/01_create_database.sql`. Schema details can be checked with `sql/02_verify_schema.sql`. Keep passwords in `.env` and do not add them to Git.
