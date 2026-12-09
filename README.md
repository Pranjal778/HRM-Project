# HRM - Human Resource Management System

A Django-based Human Resource Management System developed as a group project.

## Technologies

- Python
- Django 5.2
- Django REST Framework
- PostgreSQL
- pytest and pytest-django

## Project Structure

```text
HRM-Project/
|-- common/
|-- config/
|-- org/
|   |-- api/
|   |-- management/
|   |   |-- commands/
|   |       |-- seed_org_data.py
|   |-- migrations/
|-- tenant/
|-- manage.py
|-- requirements.txt
|-- pytest.ini
|-- README.md
|-- .gitignore
```

## Features

### Tenant Management
- Tenant model for separating organization data.
- Active/inactive tenant status.
- Tenant identification through the `X-Tenant-Id` request header for tenant-scoped API operations.

### Organization Management

The organization module includes:

- LegalEntity
- Location
- CostCenter
- JobFamily
- Grade
- Job
- OrgUnit
- OrgUnitVersion
- Position
- PositionVersion

### Organization API

- CRUD operations for organization master data.
- Effective-dated organization unit and position records.
- Organization unit hierarchy.
- Position headcount and FTE information.
- Grade salary band validation.
- Tenant-based data separation and validation.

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
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root directory.

Add your PostgreSQL connection details:

```env
DATABASE_URL=postgresql://USERNAME:PASSWORD@HOST:5432/DATABASE_NAME
LOCAL_POSTGRES_PASSWORD=YOUR_LOCAL_POSTGRES_PASSWORD
```

Replace the example values with your own database credentials.

- `DATABASE_URL` is used by the main Django settings.
- `LOCAL_POSTGRES_PASSWORD` is used by the test settings for local PostgreSQL.

Do not commit `.env` or share database credentials.

### 6. Apply database migrations

Make sure your configured PostgreSQL database is available.

```bash
python manage.py migrate
```

### 7. Create a tenant

The seed command requires an existing active tenant.

Create one using Django shell:

```bash
python manage.py shell
```

Then execute:

```python
from tenant.models import Tenant
Tenant.objects.get_or_create(name="HRM Company")
exit()
```

### 8. Seed initial organization data

```bash
python manage.py seed_org_data
```

The default tenant ID is `1`.

For another tenant:

```bash
python manage.py seed_org_data --tenant-id 2
```

The command creates the initial legal entity and location if they do not already exist.

### 9. Start the development server

```bash
python manage.py runserver
```

Development server: http://127.0.0.1:8000/

## API Endpoints

Base URL: `http://127.0.0.1:8000`

| Endpoint | Description |
|---|---|
| `/v1/` | API home |
| `/v1/tenant/` | Tenant home |
| `/v1/org/` | Organization home |
| `/v1/org/legal-entities/` | Legal entity API |
| `/v1/org/locations/` | Location API |
| `/v1/org/cost-centers/` | Cost center API |
| `/v1/org/jobs/` | Job API |
| `/v1/org/job-families/` | Job family API |
| `/v1/org/grades/` | Grade API |
| `/v1/org/org-units/` | Organization unit API |
| `/v1/org/positions/` | Position API |

For tenant-scoped API requests, include this HTTP header:

```http
X-Tenant-Id: 1
```

## Running Tests

Tests use the separate PostgreSQL configuration in `config.test_settings`.

Ensure local PostgreSQL is running and the `postgres` user has permission to create test databases.

Run all tests:

```bash
pytest -v
```

Run organization API tests:

```bash
pytest org/test_api.py -v
```

## Development Checks

Check Django configuration:

```bash
python manage.py check
```

Check whether model changes require new migrations:

```bash
python manage.py makemigrations --check --dry-run
```

## Contributors

HRM Group Project Team