# Student and Department Management System

This project manages departments and student records for a college. It uses two separate Django applications:

- `backend/` provides the REST API, database models, validation and MySQL connection.
- `client/` provides the pages in the browser and calls the API using JavaScript Fetch.

Run the backend on port 8000 and the client on port 8001.

## Project structure

```text
submission/
|-- backend/
|   |-- StudentManagementProject/
|   |-- departments/
|   |-- students/
|   |-- sql/
|   `-- manage.py
|-- client/
|   |-- StudentManagementClient/
|   |-- portal/
|   `-- manage.py
|-- postman/
|-- screenshots/
`-- README.md
```

The backend is the only project connected to MySQL. The client has no models and no database configuration.

## Requirements

- Python 3.12 or newer
- Django 6
- Django REST Framework
- MySQL 8
- MySQL Workbench or another MySQL client

## MySQL setup

Open MySQL Workbench and run:

```text
backend/sql/01_create_database.sql
```

This creates the `student_management_db` database. Then copy `backend/.env.example` to `backend/.env` and enter your MySQL account:

```text
DB_NAME=student_management_db
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=3306
```

Do not commit `.env`. It is already excluded by Git.

## Start the API

Open a terminal in the project folder:

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver 8000
```

The API will be available at `http://127.0.0.1:8000/api/`.

To check the MySQL schema, run `backend/sql/02_verify_schema.sql` in MySQL Workbench.

## Start the browser client

Open another terminal:

```bash
cd client
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py runserver 8001
```

Open `http://127.0.0.1:8001/`.

The client uses `http://127.0.0.1:8000/api` by default. You can change it by setting `API_BASE_URL` in `client/.env`.

## Main API URLs

| Purpose | URL |
|---|---|
| Department list/create | `GET/POST /api/departments/` |
| Department detail/update/delete | `GET/PUT/PATCH/DELETE /api/departments/{id}/` |
| Department students | `GET /api/departments/{id}/students/` |
| Student list/create | `GET/POST /api/students/` |
| Student detail/update/delete | `GET/PUT/PATCH/DELETE /api/students/{id}/` |
| Dashboard summary | `GET /api/dashboard/summary/` |

Useful query parameters:

```text
/api/departments/?search=computer
/api/departments/?is_active=true
/api/students/?search=asha
/api/students/?department=1
/api/students/?status=Active
```

## Department rules

- Department name and code must be unique.
- Department codes are stored in uppercase.
- The HOD, email, contact number and established date are required.
- Contact numbers must contain exactly 10 digits.
- Established date cannot be in the future.
- A department can be deleted only if it has no students.

## Student rules

- Roll number and email must be unique.
- Students must belong to an existing department.
- New students and transfers can use only active departments.
- Phone numbers must contain exactly 10 digits.
- Date of birth must not be in the future and the student must be at least 16.
- Admission date cannot be in the future.
- Percentage must be between 0 and 100.
- Gender can be Male, Female or Other.
- Status can be Active, Inactive or Graduated.

When a department is marked inactive, existing students remain in that department. They can still be edited, but the department cannot be selected for a new student or transfer.

## Pages included

- Dashboard with live totals and department-wise student counts
- Department list with search and active/inactive filter
- Add and edit department forms
- Department detail page
- Student list with search and filters
- Student registration form
- Student profile and edit form
- Student transfer to another active department

The interface includes loading messages, empty states, success notifications, field-level API errors and delete confirmation.

## Testing

Run the API tests:

```bash
cd backend
python manage.py test
```

The test suite includes department and student validation, duplicate checks, inactive departments, protected deletion, search, filters, dashboard totals and database constraints.

Postman collection:

```text
postman/Student_Department_Management.postman_collection.json
```

Import it into Postman and set `baseUrl` to `http://127.0.0.1:8000/api`.

Browser evidence checklist:

```text
screenshots/README.md
```

## Git repository

The project should be committed to `main` with the final commit ID recorded for submission.
