Organization Management Service – Backend

This project is a backend service built as part of a Backend Intern assignment.

The goal was to design and implement a multi-tenant organization management system where each organization is logically isolated using its own MongoDB collection, while global metadata is stored centrally.

The focus of this project is backend logic, data design, authentication, and scalability considerations.
No frontend is included.

What this service does (in simple terms)

Lets you create organizations

Each organization gets:

its own admin

its own MongoDB collection

Admins can:

log in

rename their organization

delete their organization

Authentication is handled using JWT tokens

All passwords are securely hashed using bcrypt

Tech Stack Used

Python 3.13

FastAPI (API framework)

MongoDB (database)

PyMongo (MongoDB driver)

bcrypt (password hashing)

JWT using python-jose

Docker and Docker Compose



High-Level Architecture--->

Client (Swagger / Postman / Curl)
        |
        v
FastAPI Service
- Routes (/org/*, /admin/*)
- JWT Authentication (Bearer token)
        |
        v
MongoDB (Master Database)
- organizations (metadata)
- admins (credentials and org mapping)
        |
        +--> Dynamic Organization Collections
             - org_companya
             - org_companyb
             - org_<org_name>





How the data is structured --->
Master Database (single database)

This database stores global metadata.

organizations collection:

organization name

dynamic collection name

reference to admin

admins collection:

admin email

hashed password

associated organization



Dynamic Organization Collections-->

For every organization created, a new MongoDB collection is generated dynamically.

Examples:

org_companya
org_companyb
org_startup_xyz


This keeps each organization’s data logically isolated.

Project Structure
backend/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
├── .env
├── .env.docker
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md


The project is intentionally kept modular and readable so each responsibility is clearly separated.

How to run the project
Option 1: Run locally (without Docker)
Prerequisites

Python 3.13 or higher

MongoDB running locally on:
mongodb://localhost:27017

Step 1: Environment variables

Create a .env file inside the backend/ folder.

MONGO_URI=mongodb://localhost:27017
MASTER_DB_NAME=org_management_master

JWT_SECRET=replace_this_with_a_random_secret
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=120

Step 2: Install dependencies
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

Step 3: Start the server
uvicorn app.main:app --reload --port 8000


Open Swagger UI:

http://127.0.0.1:8000/docs

Option 2: Run using Docker

Docker support is included to make setup easier and consistent.






Prerequisites---------->>>

Docker

Docker Compose

Docker environment file

Create .env.docker inside backend/.

MONGO_URI=mongodb://mongo:27017
MASTER_DB_NAME=org_management_master

JWT_SECRET=replace_this_with_a_random_secret
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=120

Start the application
docker compose up --build


Once running:

API: http://127.0.0.1:8000

Swagger UI: http://127.0.0.1:8000/docs

To stop:
docker compose down


To reset database:
docker compose down -v

API Overview
Create Organization

POST /org/create

Creates:
organization
admin user
dynamic MongoDB collection
Admin Login
POST /admin/login


Returns a JWT token used to access protected routes.

Get Organization
GET /org/get?organization_name=...

Fetches organization metadata from the master database.

Update Organization (Rename)
PUT /org/update?current_organization_name=...
Requires JWT
Verifies admin credentials

Creates a new collection

Migrates existing data

Removes old collection

Delete Organization

DELETE /org/delete?organization_name=...

Requires JWT

Only the organization admin can delete

Drops the dynamic collection and metadata

Authentication Flow (Simple Explanation)

Organization is created and admin is created automatically

Admin logs in using email and password

API returns a JWT token

Token is sent in request headers for protected APIs

Authorization: Bearer <JWT_TOKEN>

Design Decisions and Trade-offs
Why dynamic collections?

Easy tenant isolation

Simple cleanup by dropping a collection

Clear ownership per organization

Trade-offs

Many collections can become harder to manage at scale

Cross-organization queries are not straightforward

Renaming organizations requires data migration

Alternative approach at large scale

Single collection with organization_id field

Proper indexing and sharding

Separate databases per tenant for enterprise use cases

Notes and Assumptions

Passwords are limited to 72 bytes due to bcrypt limitations

Organization rename is treated as:

create new collection

copy data

drop old collection

Error handling is intentionally kept simple and readable



How I tested this ------>

FastAPI Swagger UI (/docs)

MongoDB shell or MongoDB Compass to verify collections

Test flow:

Create organization

Login as admin

Authorize using JWT

Update organization

Delete organization

Final Thoughts

This project focuses on clarity, correctness, and real-world backend concerns rather than over-engineering.
It is designed to be easy to understand, easy to extend, and easy to reason about.