FastAPI Auth + Tasks API
=================================
This project is a production-style REST API built with FastAPI, designed to handle user authentication, task management, and secure data handling.

Features:
- JWT-based authentication (register/login)
- SQLAlchemy ORM models for User and Task
- Task CRUD with pagination, filtering, and sorting
- Password hashing with bcrypt
- Rate limiting middleware
- SQLite database (easily switchable to PostgreSQL/MySQL)

Installation & Run:
-------------------
pip install -r requirements.txt
uvicorn app.main:app --reload

Endpoints:
- POST /auth/register — create new user
- POST /auth/login — authenticate and receive JWT
- GET /tasks — list tasks (requires auth)
- POST /tasks — create task (requires auth)
- PUT /tasks/{id} — update task
- DELETE /tasks/{id} — delete task

Purpose:
--------
Designed to demonstrate API security, database interaction, and backend architecture — suitable for portfolios or internships.
