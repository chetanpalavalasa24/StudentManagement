# StudentManagementProject (API / backend)
Django 6 + Django REST Framework + **MySQL** (database `student_management_db`). Apps: `departments`, `students`.

```bash
pip install -r requirements.txt
cp .env.example .env        # fill in YOUR MySQL user/password (never commit .env)
# MySQL Workbench: run sql/01_create_database.sql
python manage.py makemigrations departments students
python manage.py migrate
python manage.py seed_demo_data   # optional
python manage.py runserver 8000
python manage.py test             # 32 automated tests
```
Verify schema with `sql/02_verify_schema.sql`. Full API reference, rules and design notes are in the root `README.md`.
