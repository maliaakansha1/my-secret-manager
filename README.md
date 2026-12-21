# My Secret Manager

A secure backend secret management system built using Django and Django REST Framework. It enables users to securely store, manage and retrieve sensitive information such as passwords, API keys and database credentials.

The system provides encrypted storage, role-based access control, application-level permissions, secret versioning, audit logging and credential rotation through REST APIs.

## Features

- User registration, login and logout
- Token-based authentication
- Secret creation, retrieval, modification and deletion
- Fernet symmetric encryption
- Application registration and authentication
- Application-level secret access permissions
- Secret versioning and historical value retrieval
- Audit logging for security and activity tracking
- Secret expiration management
- Encryption key management and rotation
- Application credential rotation
- Application activation and deactivation
- API rate limiting and throttling
- Secure response headers
- Interactive Swagger and ReDoc documentation

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django | Backend framework |
| Django REST Framework | REST API development |
| PostgreSQL 17 | Relational database |
| Cryptography (Fernet) | Encryption and decryption |
| DRF Token Authentication | User authentication |
| drf-spectacular | OpenAPI schema generation |
| Swagger UI | Interactive API documentation |
| ReDoc | API reference documentation |
| Postman | API testing |
| DBeaver | Database management |
| Git and GitHub | Version control |

## System Architecture

The project follows a modular, layered backend architecture.

```text
User / Administrator / External Application
                     |
                     v
                 REST APIs
                     |
                     v
        Authentication and Permissions
                     |
                     v
              Views / Serializers
                     |
                     v
                Service Layer
          Encryption / Business Logic
                     |
                     v
                 Django ORM
                     |
                     v
                PostgreSQL
```

Audit logging records API activities, while throttling and security middleware provide additional protection.

## Project Structure

```text
secret-manager/
├── apps/
│   ├── accounts/
│   ├── secrets/
│   │   └── management/
│   │       └── commands/
│   │           └── rotate_encryption_key.py
│   ├── applications/
│   ├── audit/
│   └── common/
├── config/
│   ├── settings.py
│   └── urls.py
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
├── schema.yaml
└── README.md
```

## Core Modules

| Module | Responsibility |
|---|---|
| Accounts | User registration and authentication |
| Secrets | Encrypted storage, CRUD, versioning and expiration |
| Applications | Application authentication and access permissions |
| Audit | Security and activity logging |
| Common | Shared middleware and rate limiting |
| Config | Project settings and URL configuration |

## Roles and Access Control

The system supports three types of actors.

### Normal User

- Creates and manages personal secrets.
- Retrieves decrypted secret values.
- Accesses personal secret version history.
- Configures secret expiration.

### Administrator

- Registers external applications.
- Grants and revokes application permissions.
- Rotates application credentials.
- Activates and deactivates applications.
- Monitors audit logs.
- Accesses API documentation.

### External Application

- Authenticates using a Client ID and Client Secret.
- Retrieves only explicitly permitted secrets.
- Cannot create, update or delete secrets.

## API Reference

Base URL: `http://127.0.0.1:8000`

### Account APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/accounts/register/` | Register user |
| POST | `/api/v1/accounts/login/` | Authenticate user |
| POST | `/api/v1/accounts/logout/` | Invalidate authentication token |

### Secret Management APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/secrets/` | List personal secrets |
| POST | `/api/v1/secrets/` | Create encrypted secret |
| GET | `/api/v1/secrets/{id}/` | Retrieve secret metadata |
| PUT | `/api/v1/secrets/{id}/` | Update secret |
| DELETE | `/api/v1/secrets/{id}/` | Delete secret |
| GET | `/api/v1/secrets/{id}/retrieve/` | Retrieve decrypted value |
| GET | `/api/v1/secrets/{id}/versions/` | List secret versions |
| GET | `/api/v1/secrets/{id}/versions/{version}/retrieve/` | Retrieve historical value |

### Application Management APIs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/applications/` | Register application |
| GET | `/api/v1/applications/` | List applications |
| POST | `/api/v1/applications/permissions/` | Grant permission |
| GET | `/api/v1/applications/permissions/` | List permissions |
| DELETE | `/api/v1/applications/permissions/{id}/` | Revoke permission |
| POST | `/api/v1/applications/{id}/rotate-secret/` | Rotate client secret |
| PATCH | `/api/v1/applications/{id}/status/` | Update application status |
| GET | `/api/v1/applications/secrets/{id}/retrieve/` | Retrieve permitted secret |

Application management operations require administrator access. Application secret retrieval requires valid application credentials and explicit permission.

### Audit API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/audit/` | Retrieve audit logs |

Supported audit filters include `action`, `actor_type` and `status`.

## Authentication

### User and Administrator Authentication

The system uses Django REST Framework token authentication.

```http
Authorization: Token <authentication_token>
```

Tokens are generated during login and invalidated during logout.

### Application Authentication

External applications authenticate using custom HTTP headers.

```http
X-Client-ID: <client_id>
X-Client-Secret: <client_secret>
```

Application client secrets are stored as hashes and are returned in plaintext only during registration or credential rotation.

## Application Access Workflow

```text
User creates an encrypted secret
                |
Administrator registers an application
                |
Client ID and Client Secret are generated
                |
Administrator grants secret permission
                |
Application sends authenticated request
                |
System validates credentials and permission
                |
System checks secret expiration
                |
Permitted secret is decrypted and returned
```

## Database Design

| Table | Purpose |
|---|---|
| auth_user | User and administrator accounts |
| authtoken_token | Authentication tokens |
| secrets_secret | Encrypted secrets and metadata |
| secrets_secretversion | Historical encrypted values |
| applications_application | Registered applications |
| applications_applicationpermission | Application-secret access mapping |
| audit_auditlog | Security and activity records |

## Security Implementation

### Encryption

Sensitive secret values are encrypted using Fernet before being stored in PostgreSQL. Decryption is performed only during authorized retrieval.

### Access Control

User-level ownership restrictions and application-specific permissions prevent unauthorized secret access.

### Encryption Key Rotation

MultiFernet supports encryption key rotation while preserving access to existing secrets and historical versions.

### Credential Rotation

Administrators can rotate application client secrets. Previous credentials become invalid for subsequent authentication requests.

### Secret Versioning

A new encrypted version is created when a secret value changes, preserving its historical values.

### Secret Expiration

Expired secrets cannot be retrieved until their expiration configuration is appropriately updated.

### Rate Limiting

API throttling limits request frequency and helps reduce excessive API usage and repeated login attempts.

### Audit Logging

The system records actor information, actions, resource identifiers, response status and timestamps without intentionally recording sensitive credential values.

### Secure Configuration

- Environment-based configuration
- Hashed application credentials
- Secure response headers
- Cache-Control: no-store for API responses
- Administrator-only API documentation
- HTTPS-related production settings

## Installation and Setup

### Prerequisites

- Python
- PostgreSQL
- Git

### 1. Clone the repository

Clone this repository using its GitHub URL and navigate to the project directory.

### 2. Create a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named `secret_manager_db`.

### 5. Configure environment variables

Copy the example environment file.

```powershell
Copy-Item .env.example .env
```

Configure the following variables using local development values.

```env
SECRET_KEY=<django_secret_key>
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=secret_manager_db
DB_USER=postgres
DB_PASSWORD=<database_password>
DB_HOST=localhost
DB_PORT=5432

ENCRYPTION_KEY=<fernet_encryption_key>
PREVIOUS_ENCRYPTION_KEY=
```

Generate a Django secret key:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Generate a Fernet encryption key:

```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

For a fresh installation, store the generated keys in the `.env` file. Never regenerate an existing encryption key without following the key rotation procedure.

### 6. Apply database migrations

```powershell
python manage.py migrate
```

### 7. Create an administrator account

```powershell
python manage.py createsuperuser
```

### 8. Run the development server

```powershell
python manage.py runserver
```

The backend will be available at:

`http://127.0.0.1:8000/`

## API Documentation

| Documentation | URL |
|---|---|
| Django Admin | `http://127.0.0.1:8000/admin/` |
| Swagger UI | `http://127.0.0.1:8000/api/docs/swagger/` |
| ReDoc | `http://127.0.0.1:8000/api/redoc/` |
| OpenAPI Schema | `http://127.0.0.1:8000/api/schema/` |

Log in to the Django admin panel before accessing the API documentation.

Generate and validate the OpenAPI schema:

```powershell
python manage.py spectacular --file schema.yaml --validate
```

## Testing

The REST APIs are manually tested using Postman and Swagger UI. Database records can be inspected using DBeaver.

Testing covers:

- User authentication
- Secret CRUD operations
- Encryption and decryption
- Application authentication
- Permission enforcement
- Secret versioning
- Expiration validation
- Credential rotation
- Rate limiting
- Audit logging

Run existing automated tests using:

```powershell
python manage.py test
```

Comprehensive automated unit and integration testing is planned as the final development phase.




## Security Notice

This project is developed for educational and portfolio purposes. Production usage requires additional security review, infrastructure hardening, HTTPS configuration and secure key management.

Never commit environment files, authentication tokens, encryption keys, database credentials or actual secret values to version control.
