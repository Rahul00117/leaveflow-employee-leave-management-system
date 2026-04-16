# LeaveFlow

LeaveFlow is a full-stack employee leave management system built with Flask, SQLite, React, and Tailwind CSS.

## Features

- Default seeded admin account on first run.
- Role-based authentication and route protection.
- Employee creation with photo upload and default leave balances.
- Leave application, overlap checks, balance validation, and approval workflow.
- Admin dashboard with charts and exportable employee/company reports.
- Pytest coverage for core auth, leave, export, and access-control flows.

## Default Admin

- Email: `admin@company.com`
- Password: `Admin@123`

## Project Structure

```text
backend/
  app.py
  config.py
  requirements.txt
  models/
  routes/
  services/
  tests/
  uploads/
frontend/
  src/components
  src/context
  src/pages
  src/services
```

## Backend Setup

1. Create and activate a Python 3.11+ virtual environment.
2. Install backend dependencies:

```bash
cd backend
pip install -r requirements.txt
```

3. Start the Flask app:

```bash
python app.py
```

The backend runs on `http://127.0.0.1:5000`.

### Env Configuration

For stable JWT tokens across restarts, set:

```bash
LEAVEFLOW_SECRET_KEY
LEAVEFLOW_JWT_SECRET_KEY
```

See `.env.example`.

## Frontend Setup

1. Install frontend dependencies:

```bash
cd frontend
npm install
```

2. Copy `frontend/.env.example` to `frontend/.env` if needed and set `VITE_API_URL`.
3. Start the frontend:

```bash
npm run dev
```

The frontend runs on `http://127.0.0.1:5173`.

## Running Tests

```bash
cd backend
pytest
```

## API Overview

### Auth

- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/change-password`

### Admin

- `GET /api/admin/dashboard`
- `POST /api/admin/employees`
- `GET /api/admin/employees`
- `GET /api/admin/employees/:id`
- `PUT /api/admin/employees/:id`
- `POST /api/admin/employees/:id/reset-password`
- `DELETE /api/admin/employees/:id`
- `GET /api/admin/export/all`
- `GET /api/admin/export/employee/:id`
- `GET /api/admin/leaves`
- `PUT /api/admin/leaves/:id/approve`
- `PUT /api/admin/leaves/:id/reject`

### Employee

- `POST /api/leaves/apply`
- `GET /api/leaves/my`

## Business Rules Implemented

- End date cannot be before start date.
- Reason is required.
- Leave request cannot exceed remaining balance.
- Pending and approved leave requests cannot overlap.
- Balances are deducted only after approval.
- Inactive users cannot log in.
- Only admins can manage employees and approvals.
- Only employees can access leave request endpoints.
- Email and employee ID stay unique.
- Only image uploads are accepted, with Flask max upload size protection.
- Employees with `must_change_password=true` are blocked from leave endpoints until they update their password.
