# HRM – Human Resource Management System

A Django-based Human Resource Management System developed as a group project.

## Technologies Used

- Python
- Django
- PostgreSQL
- Django REST Framework (if used)

## Project Structure

```text
HRM-Project/
├── common/
├── config/
├── org/
├── tenant/
├── manage.py
├── requirements.txt
└── .gitignore
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/Pranjal778/HRM-Project.git
cd HRM-Project
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

## API Endpoints

- `/v1/` – API home
- `/v1/tenant/` – Tenant API
- `/v1/org/` – Organization API

## Contributors

HRM Group Project Team


## Day 2 – Organization Structure and Job Architecture

Implemented the following Django models:

1. LegalEntity
2. Location
3. CostCenter
4. JobFamily
5. Grade
6. Job

### Features
- Unique codes for each model within a tenant.
- Tenant-based relationships.
- Foreign key relationships between related models.
- Active/inactive status for records.
- Database migrations applied successfully.

### Migration Commands

```bash
python manage.py makemigrations org
python manage.py migrate
```
