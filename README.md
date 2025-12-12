Organization Management Service – Backend

This project is a backend service built as part of a Backend Intern assignment.
The goal was to design and implement a multi-tenant organization management system where each organization is isolated using its own MongoDB collection, while global metadata is maintained centrally.

The focus of this project is backend logic, data design, authentication, and scalability considerations. No frontend is included.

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

FastAPI – API framework

MongoDB – database

PyMongo – MongoDB driver

bcrypt – password hashing

JWT (python-jose) – authentication

How the data is structured
Master Database (single database)

This database stores global metadata:

organizations

organization name

dynamic collection name

reference to admin

admins

admin email

hashed password

associated organization

Dynamic Organization Collections

For every organization created, a new MongoDB collection is generated dynamically:

org_companya
org_companyb
org_startup_xyz

This keeps each organization’s data logically isolated.

Project Structure
backend/
├── app/
│ ├── main.py # FastAPI app entry point
│ ├── database.py # MongoDB connection & helpers
│ ├── models/ # Request/response schemas
│ ├── routes/ # API routes
│ ├── services/ # Business logic
│ └── utils/ # JWT & security helpers
├── .env
├── requirements.txt
└── README.md

The project is intentionally kept modular and readable, so each responsibility is clearly separated.

How to run the project locally
Prerequisites

Python 3.13+

MongoDB running locally on mongodb://localhost:27017

(You can also use Docker for MongoDB if needed.)

Step 1: Environment variables

Create a .env file inside the backend/ folder:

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

Once running, open:

Swagger UI → http://127.0.0.1:8000/docs

This UI is used to test all APIs interactively.

API Overview (Quick)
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

Migrates data

Removes old collection

Delete Organization

DELETE /org/delete?organization_name=...

Requires JWT

Only the organization admin can delete

Drops the dynamic collection and metadata

Authentication Flow (Simple Explanation)

Organization is created → admin is created automatically

Admin logs in using email + password

API returns a JWT token

Token is sent in headers for protected APIs:

Authorization: Bearer <JWT_TOKEN>

Design Decisions & Trade-offs
Why dynamic collections?

Easy tenant isolation

Simple cleanup (drop collection)

Clear ownership per organization

Trade-offs

Too many collections can become hard to manage at scale

Cross-organization queries are not easy

Renaming orgs requires data migration

What could be done differently at large scale?

Single collection with organization_id field

Proper indexing and sharding

Separate databases per tenant for enterprise use cases

Notes & Assumptions

Passwords are limited to 72 bytes (bcrypt limitation)

Organization rename is treated as:

create new collection

copy data

drop old collection

Error handling is kept simple and readable

How I tested this

All APIs were tested using:

FastAPI Swagger UI (/docs)

MongoDB shell / Compass to verify collections

Test flow:

Create organization

Login as admin

Authorize using JWT

Update organization

Delete organization

Final Thoughts

This project focuses on clarity, correctness, and real-world backend concerns rather than over-engineering.
It is designed to be easy to understand, easy to extend, and easy to reason about.
