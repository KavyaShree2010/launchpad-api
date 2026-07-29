# 🚀 LaunchPad API

A RESTful Project Management API built using **Flask**, **PostgreSQL**, **SQLAlchemy**, **JWT Authentication**, **Flask-Migrate**, and **Docker**. This project demonstrates secure authentication, CRUD operations, database migrations, and containerized deployment following backend development best practices.

---

## 📖 Overview

LaunchPad is a backend API for managing projects. It allows users to create, retrieve, update, and delete projects while securing protected endpoints using JWT authentication.

---

## ✨ Features

- 🔐 JWT Authentication
- 📁 Complete CRUD Operations
- 🗄️ PostgreSQL Database
- ⚡ SQLAlchemy ORM
- 🔄 Flask-Migrate Database Migrations
- 🐳 Docker & Docker Compose Support
- 🌍 Environment Variable Configuration
- 📡 RESTful API Design

---

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Flask | Backend Framework |
| PostgreSQL | Relational Database |
| SQLAlchemy | ORM |
| Flask-JWT-Extended | Authentication |
| Flask-Migrate | Database Migrations |
| Docker | Containerization |
| Docker Compose | Multi-container Management |

---

## 📂 Project Structure

```text
LaunchPad/
│── migrations/
│── screenshots/
│── app.py
│── config.py
│── extensions.py
│── models.py
│── routes.py
│── Dockerfile
│── docker-compose.yml
│── requirements.txt
│── README.md
│── .env
```

---

## 🗄️ Database Schema

### Project

| Field | Type |
|-------|------|
| id | Integer |
| name | String |
| description | String |

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | Home Endpoint |
| POST | `/login` | Generate JWT Token |
| GET | `/projects` | Get All Projects *(Protected)* |
| POST | `/projects` | Create Project |
| PUT | `/projects/<id>` | Update Project |
| DELETE | `/projects/<id>` | Delete Project |

---

## 🔐 Authentication

This API uses **JWT (JSON Web Tokens)** for securing protected endpoints.

Include the token in the Authorization header:

```text
Authorization: Bearer <your_access_token>
```

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/<YOUR_GITHUB_USERNAME>/LaunchPad.git
cd LaunchPad
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Virtual Environment

**Windows**

```bash
venv\Scripts\activate
```

**Linux/macOS**

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file.

```env
DATABASE_URL=postgresql://username:password@localhost:5432/launchpad
JWT_SECRET_KEY=your-secret-key
```

### Run Database Migrations

```bash
flask db upgrade
```

### Start the Application

```bash
python app.py
```

---

## 🐳 Docker

Build and start the application:

```bash
docker compose up --build
```

---

## 📸 API Demonstration

### 🏠 Home Endpoint

Returns a welcome message confirming that the API is running.

![Home Endpoint](screenshots/home.png)

---

### ➕ Create Project

Creates a new project in the PostgreSQL database.

![Create Project](screenshots/create-project.png)

---

### 📋 Get Projects

Retrieves all stored projects from the database.

![Get Projects](screenshots/get-projects.png)

---

### 🐳 Docker Deployment

Application running inside Docker with PostgreSQL.

![Docker](screenshots/docker.png)

---

## 📚 Concepts Demonstrated

- REST API Development
- CRUD Operations
- JWT Authentication
- PostgreSQL Integration
- SQLAlchemy ORM
- Flask-Migrate
- Docker & Docker Compose
- Environment Variables
- Project Structure Best Practices

---

## 🚀 Future Improvements

- User Registration
- Role-Based Authentication
- Pagination
- Search & Filtering
- API Documentation with Swagger
- Unit & Integration Testing
- CI/CD Pipeline

---

## 👩‍💻 Author

**Kavyashree**

- GitHub: https://github.com/KavyaShree2010

---

## ⭐ Support

If you found this project helpful, consider giving it a ⭐ on GitHub!