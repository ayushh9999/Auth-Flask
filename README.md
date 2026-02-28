<div align="center">

# 🔐 Flask Secure Auth

**A production-ready authentication REST API with JWT tokens, bcrypt hashing, and PostgreSQL.**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16+-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![JWT](https://img.shields.io/badge/JWT-Auth-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

<br/>

[Features](#-features) · [Quick Start](#-quick-start) · [API Docs](#-api-endpoints) · [Architecture](#-project-structure) · [Security](#-security)

</div>

---

## ✨ Features

| | Feature | Details |
|:---:|---|---|
| 📝 | **User Registration** | Email + username + strong password validation |
| 🔑 | **Login & Tokens** | Short-lived access token (15 min) + long-lived refresh token (30 days) |
| 🔄 | **Token Refresh** | Stored in DB, individually revocable |
| 🚪 | **Logout** | Revokes all refresh tokens for the user |
| 🔒 | **Password Change** | Verifies current password, auto-revokes all sessions |
| 👤 | **User Profile** | `GET /api/auth/me` — fetch current user info |
| 👑 | **Admin Endpoint** | Paginated user list (admin-only) |
| 🛡️ | **bcrypt Hashing** | 12 rounds cost factor (configurable) |
| ✅ | **Input Validation** | Marshmallow schemas with strong password rules |
| ⏱️ | **Rate Limiting** | Flask-Limiter — 200/day, 50/hour |
| 🌐 | **CORS** | Configurable cross-origin support |
| 🎨 | **Frontend** | Built-in Tailwind CSS single-page UI |

---

## 🛠️ Tech Stack

<table>
  <tr>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/flask/flask-original.svg" width="40"/><br/><b>Flask 3.1</b></td>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/postgresql/postgresql-original.svg" width="40"/><br/><b>PostgreSQL</b></td>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="40"/><br/><b>Python 3.11+</b></td>
    <td align="center"><img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/tailwindcss/tailwindcss-original.svg" width="40"/><br/><b>Tailwind CSS</b></td>
  </tr>
</table>

**Core Libraries:** PyJWT · bcrypt · SQLAlchemy · Flask-Migrate · Marshmallow · Flask-CORS · Flask-Limiter

---

## 📸 Preview

<div align="center">
  <img src="https://via.placeholder.com/700x400/1e293b/38bdf8?text=🔐+Login+Page" alt="Login Page" width="45%"/>
  &nbsp;&nbsp;
  <img src="https://via.placeholder.com/700x400/1e293b/38bdf8?text=📊+Dashboard" alt="Dashboard" width="45%"/>
</div>

> 💡 *Replace the placeholder images above with actual screenshots of your app!*

---

## 🚀 Quick Start

### Prerequisites

- 🐍 Python 3.11+
- 🐘 PostgreSQL (local or cloud like [Neon](https://neon.tech))

### 1️⃣ Clone & Setup

```bash
git clone https://github.com/your-username/flask-auth.git
cd flask-auth

# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate        # 🪟 Windows
source venv/bin/activate     # 🍎 macOS / 🐧 Linux

# Install dependencies
pip install -r requirements.txt
```

### 2️⃣ Configure Environment

```bash
copy .env.example .env       # 🪟 Windows
cp .env.example .env         # 🍎 macOS / 🐧 Linux
```

Edit `.env` with your settings:

```env
FLASK_ENV=development
SECRET_KEY=your-super-secret-key
JWT_SECRET_KEY=your-jwt-secret-key
DATABASE_URL=postgresql://user:password@localhost:5432/flask_auth
```

> ⚠️ **Never commit `.env` to version control!** Use strong, random secrets in production.

### 3️⃣ Database Setup

```bash
flask --app app db init
flask --app app db migrate -m "initial"
flask --app app db upgrade
```

### 4️⃣ Run the Server

```bash
flask --app app run --debug
```

🎉 Visit **http://localhost:5000** to see the app!

---

## 📡 API Endpoints

### 🔓 Public Routes

| Method | Endpoint | Description |
|:---:|---|---|
| `POST` | `/api/auth/register` | 📝 Register a new user |
| `POST` | `/api/auth/login` | 🔑 Login and get tokens |
| `POST` | `/api/auth/refresh` | 🔄 Refresh access token |
| `GET` | `/api/health` | 💚 Health check |

### 🔒 Protected Routes (Bearer Token Required)

| Method | Endpoint | Description |
|:---:|---|---|
| `GET` | `/api/auth/me` | 👤 Get current user profile |
| `PUT` | `/api/auth/change-password` | 🔒 Change password |
| `POST` | `/api/auth/logout` | 🚪 Revoke all refresh tokens |
| `GET` | `/api/auth/users` | 👑 List users (admin only) |

---

## 📋 Example Requests

<details>
<summary>📝 <b>Register</b></summary>

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "username": "alice",
    "password": "Str0ng!Pass",
    "confirm_password": "Str0ng!Pass"
  }'
```

**Response** `201 Created`
```json
{
  "message": "User registered successfully",
  "user": {
    "id": "a1b2c3d4-...",
    "email": "alice@example.com",
    "username": "alice"
  }
}
```
</details>

<details>
<summary>🔑 <b>Login</b></summary>

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "alice@example.com",
    "password": "Str0ng!Pass"
  }'
```

**Response** `200 OK`
```json
{
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci...",
  "user": { "id": "...", "email": "alice@example.com", "username": "alice" }
}
```
</details>

<details>
<summary>👤 <b>Get Profile</b></summary>

```bash
curl http://localhost:5000/api/auth/me \
  -H "Authorization: Bearer <access_token>"
```

**Response** `200 OK`
```json
{
  "user": {
    "id": "a1b2c3d4-...",
    "email": "alice@example.com",
    "username": "alice",
    "is_admin": false,
    "created_at": "2026-03-01T12:00:00"
  }
}
```
</details>

<details>
<summary>🔄 <b>Refresh Token</b></summary>

```bash
curl -X POST http://localhost:5000/api/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "<refresh_token>"}'
```

**Response** `200 OK`
```json
{
  "access_token": "eyJhbGci..."
}
```
</details>

<details>
<summary>🔒 <b>Change Password</b></summary>

```bash
curl -X PUT http://localhost:5000/api/auth/change-password \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "Str0ng!Pass",
    "new_password": "N3w!Passw0rd",
    "confirm_new_password": "N3w!Passw0rd"
  }'
```
</details>

---

## 📁 Project Structure

```
flask-auth/
│
├── 📄 app.py              # Application factory & entry point
├── ⚙️ config.py            # Configuration classes (dev/prod/test)
├── 🔗 extensions.py        # SQLAlchemy & Migrate instances
├── 🗃️ models.py            # User & RefreshToken models
├── ✅ schemas.py            # Marshmallow validation schemas
├── 🔐 auth_utils.py        # JWT helpers & decorators
├── 🛣️ routes.py             # Auth blueprint with all endpoints
├── 📦 requirements.txt     # Python dependencies
├── 🔒 .env.example         # Environment variable template
├── 🚫 .gitignore
├── 📖 README.md
│
├── 📂 templates/
│   └── 🎨 index.html       # Tailwind CSS frontend (SPA)
│
└── 📂 migrations/          # Alembic database migrations
```

---

## 🔐 Security

| Measure | Implementation |
|---|---|
| 🔑 Password Hashing | bcrypt with 12 rounds cost factor |
| ⏰ Access Token Expiry | 15 minutes (configurable) |
| 📅 Refresh Token Expiry | 30 days (configurable) |
| 🗄️ Server-side Token Storage | Refresh tokens stored in DB, individually revocable |
| 🔄 Session Invalidation | Password change revokes all existing sessions |
| 🛡️ Rate Limiting | 200 requests/day, 50 requests/hour |
| ✅ Input Validation | Strong password rules (upper + lower + digit + special char) |
| 🌐 CORS Protection | Configurable cross-origin resource sharing |

---

## 🧪 Testing

All **15 tests** pass:

```
  ✅ Register                  ✅ Duplicate email blocked
  ✅ Weak password rejected    ✅ Login
  ✅ Wrong password rejected   ✅ GET /me
  ✅ No token rejected         ✅ Refresh token
  ✅ Change password           ✅ Old refresh revoked
  ✅ Login new password        ✅ Logout
  ✅ Health check              ✅ Frontend loads
  ✅ 404 handler
```

---

## 🗺️ Roadmap

- [ ] 📧 Email verification on registration
- [ ] 🔁 Password reset via email link
- [ ] 🛡️ Two-factor authentication (2FA)
- [ ] 🐳 Docker & Docker Compose setup
- [ ] 📊 Admin dashboard UI
- [ ] 🧪 Pytest test suite with CI/CD

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">

**⭐ Star this repo if you found it useful!**

Made with ❤️ using Flask & Python

</div>
