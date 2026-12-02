# Student & Department Management System

Full-stack Django project made of **two independent Django projects**:

| Folder | Project | Role | Port |
|---|---|---|---|
| `backend/` | **StudentManagementProject** | Django 6 + DRF REST API. Owns the models, validation, migrations and the **only** MySQL connection. | `8000` |
| `client/` | **StudentManagementClient** | Django project that only serves HTML/CSS/JS pages. No models, no database. Talks to the API with the **JavaScript Fetch API** (used consistently everywhere). | `8001` |
| `postman/` | Postman collection | 56 requests / 102 assertions: success **and** failure scenarios. | – |
| `screenshots/` | Evidence | Dashboard, department and student workflows. | – |

Data flow: Browser → client pages → Fetch API → Django REST Framework → serializers/validation → Django ORM → **MySQL**.

---------------------------------------------------------------------

## 1. Prerequisites
* Python **3.12+** (required by Django 6)
* **MySQL 8.0.16+** (CHECK constraints are enforced from this version) and MySQL Workbench (or any client)
* Windows only, if `mysqlclient` fails to install: use Python 3.12/3.13 (wheels are available) or install the MySQL C connector / Visual C++ build tools.

## 2. MySQL setup (no passwords are stored in the repository)
1. In MySQL Workbench run `backend/sql/01_create_database.sql` (creates `student_management_db`, utf8mb4).
2. Copy `backend/.env.example` to `backend/.env` and put **your own** MySQL user/password in it. `.env` is git-ignored.

## 3. Backend (API) — `http://127.0.0.1:8000/`
```bash
cd backend
python -m venv venv
venv\Scripts\activate            # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt

python manage.py makemigrations          # no changes expected - migration files are included
python manage.py makemigrations departments
python manage.py makemigrations students
python manage.py migrate
python manage.py seed_demo_data          # optional: demo departments & students
python manage.py runserver 8000
```
Verify the schema: run `backend/sql/02_verify_schema.sql` in Workbench (tables, primary keys, unique keys,
FK `students_student.department_id → departments_department.id` with `ON DELETE RESTRICT`, CHECK constraints, applied migrations).

## 4. Client — `http://127.0.0.1:8001/`
```bash
cd client
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py runserver 8001
```
The API URL is configurable: set `API_BASE_URL` in `client/.env` (default `http://127.0.0.1:8000/api`).
CORS on the API allows `http://127.0.0.1:8001` (and `http://localhost:8001`); change via `CORS_ALLOWED_ORIGINS` in `backend/.env`.

> Start the **backend first**, then the client. Open <http://127.0.0.1:8001/>.

## 5. Testing
**Automated backend tests (32)** — validation, uniqueness, dates, age, percentage, inactive-department rule, protected delete, search/filter, DB check constraint:
```bash
cd backend && python manage.py test
```
(Django creates and drops a temporary `test_student_management_db` on your MySQL server - the MySQL user needs CREATE privilege.)

**Postman:** import `postman/Student_Department_Management.postman_collection.json`, make sure `baseUrl` = `http://127.0.0.1:8000/api`,
and run the whole collection with the **Collection Runner** (requests are ordered and clean up after themselves; re-runnable).
Optional CLI: `npx newman run postman/Student_Department_Management.postman_collection.json`.

**Browser end-to-end:** follow the checklist in `screenshots/README.md`.

## 6. REST API
| Method & URL | Behaviour | Success |
|---|---|---|
| `GET /api/departments/` | list; `?search=` (name/code), `?is_active=true\|false` | 200 |
| `POST /api/departments/` | create | 201 |
| `GET /api/departments/{id}/` | retrieve (includes `student_count`) | 200 |
| `PUT` / `PATCH /api/departments/{id}/` | update / partial update | 200 |
| `DELETE /api/departments/{id}/` | delete only if no students are linked, otherwise **400** with a clear message | 204 |
| `GET /api/departments/{id}/students/` | students of one department (supports `search`, `status`) | 200 |
| `GET /api/students/` | list; `?search=` (name/roll, multi-word), `?department=`, `?status=` | 200 |
| `POST /api/students/` | create | 201 |
| `GET /api/students/{id}/` | retrieve (includes department name/code/active flag) | 200 |
| `PUT` / `PATCH /api/students/{id}/` | update / partial update / **transfer** (`{"department": id}`) | 200 |
| `DELETE /api/students/{id}/` | delete | 204 |
| `GET /api/dashboard/summary/` | totals, active/inactive/graduated students, department-wise counts (live from MySQL) | 200 |

Optional pagination: add `?page=1&page_size=10` (lists are returned in full otherwise).
Errors: `400` invalid input, `404` not found, `405` unsupported method — always in one envelope, never a stack trace:
```json
{ "status": "error", "message": "Validation failed. Please correct the highlighted fields.",
  "errors": { "email": ["Enter a valid email address."] } }
```

## 7. Business rules & design decisions
* **Department:** name and code unique (case-insensitive), name/HOD trimmed, code saved uppercase, email unique & valid, contact exactly 10 digits, established date not in the future, `is_active` default `True`, `created_at/updated_at` automatic.
* **Student:** roll number & email unique, names/address/course required, phone exactly 10 digits (stored as text), age ≥ 16, dates not in the future, percentage 0–100 (`DecimalField(5,2)`), gender Male/Female/Other, status Active/Inactive/Graduated (default Active). Graduated students are **not** counted as active.
* **Relationship:** `Student.department = ForeignKey(Department, on_delete=PROTECT, related_name="students")` → a department with students cannot be deleted (API returns 400 with the number of students).
* **Database constraints:** primary keys, unique keys, foreign key, CHECK constraints (percentage range, 10-digit phones, valid status and gender).
* **Deactivated departments (documented policy):** existing students stay linked and keep their data; they can still be edited, but nobody can be admitted/transferred **into** an inactive department. The client shows such a department clearly (“inactive” badge, warning on the profile, “inactive – current” option on the edit form).
* **Primary keys:** Django default auto `BigAutoField` `id`.
* **Security:** credentials only via environment / ignored `.env`; DEBUG off by default; the client escapes all user data (DOM `textContent`, no `innerHTML`); CORS limited to the client origin.

## 8. Client screens (all data from the API)
1. **Dashboard** `/` – KPI cards, department-wise bars + table, quick navigation.
2. **Department list** `/departments/` – search, status filter, View/Edit/Delete, student count.
3. **Add/Edit department** `/departments/new/`, `/departments/{id}/edit/` – client checks + backend field errors.
4. **Student list** `/students/` – search, department & status filters, View/Edit/Delete.
5. **Student registration** `/students/new/` – department dropdown from `GET /api/departments/?is_active=true`.
6. **Student profile / edit** `/students/{id}/`, `/students/{id}/edit/` – prepopulated form, department **transfer** panel.
(Extra: department detail page `/departments/{id}/` listing its students.)

## 9. Git workflow (required by the assignment)
```bash
git init && git checkout -b main
git add README.md .gitignore && git commit -m "chore: add README and gitignore" && git branch -M main
git checkout -b feature/backend-setup      # commit models, serializers, views, migrations in small commits
git checkout -b feature/client-ui          # commit client templates, CSS, JS in small commits
git checkout -b feature/testing-docs       # postman collection, screenshots, final README
git checkout main
git merge --no-ff feature/backend-setup && git merge --no-ff feature/client-ui && git merge --no-ff feature/testing-docs
git remote add origin <YOUR-REPO-URL> && git push -u origin --all
git rev-parse HEAD                         # <- Final Commit ID to submit
```
