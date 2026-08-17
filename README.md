# AioAuth - Production-Grade Authentication System

**AioAuth** is an enterprise-grade, async-first, highly secure, modular authentication and identity management solution built with **Python 3.11+**, **FastAPI**, **SQLAlchemy 2.0 (Async)**, **Argon2id**, **Redis**, and **Vite + React (SaaS Landing Page with Purple Glow Theme)**.

---

## 🌟 Features

- **Secure Password Hashing**: Argon2id (Memory-hard password hashing with custom parameter tuning).
- **Session Management**: Session tracking with device fingerprinting, active session listing, single & global logout.
- **Access & Refresh Tokens**: Short-lived JWT Access Tokens (15m) + Long-lived Refresh Tokens (7d).
- **Refresh Token Rotation**: Automatic token rotation on refresh with **Family Revocation on Token Reuse Detection**.
- **Multi-Factor Authentication (MFA/2FA)**: TOTP (Google Authenticator / Authy / Bitwarden) with AES-256-GCM encrypted secrets at rest + 10 single-use Argon2id hashed recovery codes.
- **OAuth2 / Social Login**: Google & GitHub OAuth2 providers with PKCE support and state challenge verification.
- **Role-Based Access Control (RBAC)**: Dynamic FastAPI authorization dependency injection (`@require_permission("user:delete")`).
- **API Key Management**: Service-to-service authentication with SHA-256 hashed keys, prefixes, and single-click revocation.
- **Brute-Force & Rate Limit Protection**: Sliding-window rate limiting on critical routes + Account lockout policy.
- **Security & Audit Event Logging**: Structured audit logs and security event triggers with automatic credential masking.
- **SaaS Landing Page**: Neon purple glow themed React site in `/site` with interactive auth simulator, pricing plans, and Vercel / Supabase 1-click deployment guide.

---

## 📁 Architecture & Folder Structure

```text
aioauth/
├── core/                        # Configuration, Cryptography, JWT, Logging, Base Exceptions
├── identity/                    # User entities, credentials, API key service
├── authentication/              # Login, Registration, Session tracking, Token rotation, MFA
├── authorization/               # Roles, Permissions, RBAC dependencies
├── oauth/                       # Google & GitHub OAuth2 abstraction & callbacks
├── admin/                       # User management, audit logs, security events
├── infrastructure/              # Async SQLAlchemy DB connection, Redis client, Email client
├── api/                         # FastAPI routes, schemas, security headers & rate limiter middleware
├── site/                        # Vite + React Purple Glow SaaS Landing Page
├── tests/                       # Unit, Security, and Integration test suite
├── Dockerfile                   # Production multi-stage Docker build
├── docker-compose.yml           # Local orchestration (API + Postgres + Redis + MailHog)
└── vercel.json                  # Vercel deployment configuration
```

---

## 🚀 Quick Start & Installation

### Prerequisites
- Python 3.11+
- PostgreSQL (or Supabase Postgres connection)
- Redis (Optional: runs in memory-fallback mode if Redis is offline)
- Node.js 18+ (for building SaaS Landing site)

### 1. Clone & Local Backend Setup
```bash
# Clone project repository
git clone https://github.com/your-org/aioauth.git
cd aioauth

# Create virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
```

### 2. Run Database & Application
```bash
# Start FastAPI application server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
API Documentation will be available at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 3. Run SaaS Landing Page
```bash
cd site
npm install
npm run dev
```
Landing page will be available at [http://localhost:3000](http://localhost:3000).

---

## 🐳 Docker Deployment

Run the complete stack (FastAPI + PostgreSQL + Redis + MailHog) using Docker Compose:

```bash
docker-compose up --build -d
```

- **AioAuth API**: `http://localhost:8000`
- **MailHog Web UI (Emails)**: `http://localhost:8025`

---

## ⚡ Deployment to Vercel & Supabase

### 1. Supabase Postgres Database Connection
In your `.env` or Vercel Environment Variables, set `DATABASE_URL` to your Supabase connection string:
```text
DATABASE_URL=postgresql+asyncpg://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT].supabase.co:5432/postgres
```

### 2. Vercel 1-Click Deployment
The repository includes `vercel.json` configured for serverless Python FastAPI routes and static React frontend hosting. Simply import the repository in Vercel and set the environment variables.

---

## 🧪 Testing

Run the automated test suite with Pytest:

```bash
pytest -v
```

Tests include:
- `tests/unit/test_security.py`: Argon2id password hashing, AES-256-GCM encryption, JWT decoding.
- `tests/security/test_security_threats.py`: Refresh token family rotation & reuse detection.

---

## 📄 License & Security

Released under the MIT License. Built with Secure-By-Default principles for high-reliability production applications.
