-- Run AFTER "python manage.py migrate" to verify tables, PKs, unique keys, FK and CHECK constraints.
USE student_management_db;
SHOW TABLES;

SHOW CREATE TABLE departments_department;
SHOW CREATE TABLE students_student;

-- Primary keys / unique indexes
SHOW INDEX FROM departments_department;
SHOW INDEX FROM students_student;

-- Foreign key students_student.department_id -> departments_department.id (ON DELETE RESTRICT)
SELECT CONSTRAINT_NAME, TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'student_management_db' AND REFERENCED_TABLE_NAME IS NOT NULL;

SELECT CONSTRAINT_NAME, DELETE_RULE FROM information_schema.REFERENTIAL_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = 'student_management_db';

-- CHECK constraints (MySQL 8.0.16+)
SELECT TABLE_NAME, CONSTRAINT_NAME, CHECK_CLAUSE
FROM information_schema.CHECK_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = 'student_management_db';

-- Applied migrations
SELECT app, name, applied FROM django_migrations WHERE app IN ('departments','students');
