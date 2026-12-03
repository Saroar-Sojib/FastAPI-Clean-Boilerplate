# FastAPI Clean Boilerplate

A **modern, secure, and production-ready backend boilerplate** built with **FastAPI** using **Clean Architecture** principles. It covers the essentials every backend needs (auth, RBAC, audit log, file storage), so you can start building your own domain modules right away.

> Looking for the LLM gateway / client API-key / chat management example? It lives on the `example/llm-saas` branch.

---

## Features

* **JWT Authentication** – Secure token-based authentication with Redis-backed logout/revocation.
* **Password Reset & Email Verification** – Single-use, hashed, expiring email links.
* **Role-Based Access Control (RBAC)** – Granular permissions for users and roles.
* **Redis Integration** – Permission cache and token denylist.
* **File Storage** – MinIO (S3-compatible) uploads with per-file ownership, size limit and checksums.
* **Audit Log** – Automatic CREATE/UPDATE/DELETE history.
* **Clean Architecture** – Separation of concerns: controllers, services, repositories, and models.
* **Docker-Ready** – Start the project quickly with Docker Compose.
* **Alembic Migrations** – Database migrations for schema management.

---

## Tech Stack

* **Backend:** FastAPI
* **Database:** PostgreSQL / SQLite (configurable)
* **Cache:** Redis
* **Storage:** MinIO (S3-compatible)
* **Authentication:** JWT / OAuth2-ready
* **Other Tools:** Pydantic, Alembic, HTTPX, Docker

---

## Folder Structure

```
fastapi-clean-boilerplate/
│
├── app/
│   ├── api/             # REST API routes
│   ├── core/            # Settings, config, and utilities
│   ├── services/        # Business logic
│   ├── repositories/    # Database access layer
|   ├── schemas/         # Pydantic 
│   ├── models/          # Pydantic & ORM models
│   ├── workers/         # Background tasks
│   └── main.py          # FastAPI app entry point
│
├── migrations/          # Database migrations (Alembic)
├── tests/               # Unit & integration tests
├── requirements.txt
└── README.md
```

---

## Quick Start

**Docker Compose ready:**
just need to set some credentials. here is the guidance 
1. create an initial db in your local and add in .env.docker file 
2. same goes for redis. if you want then you can uncomment docker-compose redis part 
3. then run this command 
```bash
alembic revision --autogenerate "initial migrations"
```
```bash
alembic upgrade head 
```
```bash
docker-compose up --build
```

All services (FastAPI, PostgreSQL, Redis, MinIO) will start automatically.

> No need to manually create `.env` or install dependencies if already committed to Git.

**Alembic Migrations:**

```bash
docker-compose exec app alembic upgrade head
```

---

## Auth & RBAC

Single-tenant RBAC: `user -> roles -> (resource, action) permissions`.

* **Modules:** `auth` (sign-in/tokens), `users` (identity/profile), `rbac` (roles, permissions, assignments, resolver).
* **Guard an endpoint:** `actor: User = Depends(require_permission("user", "update"))` from `app.modules.rbac.dependencies`.
* **Default roles** (`app/modules/rbac/constants.py`): `super_admin` (everything), `admin` (everything except `role:manage`), `auditor` (read-only), `user` (self-service; given on sign-up).
* **Caching:** each user's permission set is cached in Redis for 5 minutes and invalidated on any role/permission/assignment change.
* **Logout / revocation** is Redis-backed. Without Redis the app still works, but logout is not enforced until tokens expire.

First-time setup after `alembic upgrade head`:

```bash
python -m scripts.seed_rbac                                 # default roles + permissions (idempotent)
python -m scripts.bootstrap_super_admin you@example.com     # make a user super_admin
```

Adding a new permission: add `(resource, action, name)` to `DEFAULT_PERMISSIONS` (and to a role in `ROLE_GRANTS`), then re-run `seed_rbac`.

| Endpoint | Permission |
|---|---|
| `POST /api/v1/auth/signup, /signin, /refresh` | public |
| `POST /api/v1/auth/logout, /logout-all, /change-password`, `GET /api/v1/auth/me` | any signed-in user |
| `/api/v1/users/*` | `user:read/create/update/delete` |
| `/api/v1/rbac/{roles,permissions}/*`, `/api/v1/rbac/users/{id}/roles` | `role:read` / `role:manage` |
| `POST /api/v1/auth/forgot-password, /reset-password, /verify-email` | public (token from the email) |
| `POST /api/v1/auth/verify-email/request` | any signed-in user |
| `/api/v1/files/*` | `file:read/create/delete`, own files only; `file:manage` for everyone's |

---

## Usage

* **Authentication:** Obtain JWT tokens via `POST /api/v1/auth/signin`
* **Users & RBAC:** Manage users, roles and permissions under `/api/v1/users` and `/api/v1/rbac`
* **Audit Log:** Read change history under the audit endpoints
* **File Storage:** `POST /api/v1/files/` (multipart) to upload, `GET /api/v1/files/{id}/url` for a 1-hour download link
* **Password reset:** `POST /auth/forgot-password` emails `{FRONTEND_URL}/reset-password?token=...`; the frontend posts the token and new password to `POST /auth/reset-password`
* **Email verification:** sent on signup (and via `POST /auth/verify-email/request`); the frontend posts the token to `POST /auth/verify-email`

Optional settings (`.env`):

| Variable | Default | |
|---|---|---|
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM`, `SMTP_STARTTLS` | unset, 587, -, -, `no-reply@example.com`, true | Without `SMTP_HOST`, emails are written to the log instead of sent |
| `FRONTEND_URL` | `http://localhost:3000` | Base of the links in emails |
| `PASSWORD_RESET_TOKEN_MINUTES` | 30 | |
| `EMAIL_VERIFY_TOKEN_HOURS` | 24 | |
| `MAX_UPLOAD_SIZE_MB` | 10 | |

---

## Contributing

Contributions are welcome! Follow these steps:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/YourFeature`
3. Commit your changes: `git commit -m 'Add your feature'`
4. Push to the branch: `git push origin feature/YourFeature`
5. Open a Pull Request

---

## License

This project is licensed under the **MIT License** – see the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

* [FastAPI](https://fastapi.tiangolo.com/) – High-performance Python framework
* [Redis](https://redis.io/) – In-memory caching
* [MinIO](https://min.io/) – Object storage
* [JWT](https://jwt.io/) – Secure token-based authentication
* [Docker](https://www.docker.com/) – Containerized deployment
* Inspired by **Clean Architecture** principles for maintainable code

---

### Recruiter-Friendly Notes

This project demonstrates:

* **Advanced backend engineering** with FastAPI and clean architecture
* **Scalable system design** with caching and object storage
* **Security-first mindset** using JWT, token revocation and RBAC
* **Production-ready setup** using Docker and Alembic migrations

