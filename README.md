# FastAPI Clean Boilerplate

A **modern, secure, and production-ready chat management system** built with **FastAPI** using **Clean Architecture** principles. This boilerplate covers all essential backend features for a scalable chat application, making it ideal for startups, projects, or learning advanced backend patterns.

---

## Features

* **JWT Authentication** – Secure token-based authentication for users and clients.
* **Role-Based Access Control (RBAC)** – Granular permissions for users and roles.
* **Rate Limiting** – Protects APIs from abuse and ensures fair usage.
* **Redis Integration** – Caching for fast responses and session management.
* **MinIO Integration** – S3-compatible object storage for chat attachments.
* **Client API Keys** – Support for client-specific API keys for external access.
* **LLM Calls Integration** – Ready for Large Language Model (LLM) calls in chat.
* **Chat Management** – Fully structured chat flows, message storage, and management.
* **Clean Architecture** – Separation of concerns: controllers, services, repositories, and models.
* **Docker-Ready** – Start the project quickly with Docker Compose.
* **Alembic Migrations** – Database migrations for schema management.

---

## Tech Stack

* **Backend:** FastAPI
* **Database:** PostgreSQL / SQLite (configurable)
* **Cache & Rate Limit:** Redis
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
│   ├── workers/         # Background tasks (Redis, LLM calls)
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

## Usage

* **Authentication:** Obtain JWT token via `/auth/login`
* **Client API:** Use API key for client access to `/client/chat` endpoints
* **Chat Management:** Create, read, and manage chat sessions and messages
* **Rate Limit:** Requests automatically limited per client/user
* **File Storage:** Upload chat attachments to MinIO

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
* [Redis](https://redis.io/) – In-memory caching and rate limiting
* [MinIO](https://min.io/) – Object storage
* [JWT](https://jwt.io/) – Secure token-based authentication
* [Docker](https://www.docker.com/) – Containerized deployment
* Inspired by **Clean Architecture** principles for maintainable code

---

### Recruiter-Friendly Notes

This project demonstrates:

* **Advanced backend engineering** with FastAPI and clean architecture
* **Scalable system design** with caching, rate limiting, and storage
* **Security-first mindset** using JWT, RBAC, and client API keys
* **Integration-ready design** for modern workflows including LLM calls
* **Production-ready setup** using Docker and Alembic migrations

