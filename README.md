# 🤖 Domain-Specific AI Chatbot

A production-ready, LLM-powered chatbot that answers questions **only** from a selected domain. Built with Python, Groq API (Llama 3.3 70B), and clean OOP architecture. Features a **FastAPI backend**, **Google OAuth authentication**, **passwordless email OTP login**, and a modern web interface.

![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)
![License MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg?logo=fastapi\&logoColor=white)
![Google OAuth](https://img.shields.io/badge/Google%20OAuth-4285F4.svg?logo=google\&logoColor=white)

---

## 📋 Table of Contents

* Features
* Authentication
* How It Works
* Project Structure
* Quick Start
* Usage
* Domain Configuration
* API Reference
* Testing
* Future Improvements

---

## ✨ Features

| Feature                | Description                                      |
| ---------------------- | ------------------------------------------------ |
| 🔐 Multi-Auth System   | Google OAuth + Email/Password + Passwordless OTP |
| 📧 Gmail OTP           | Secure passwordless login for Google users       |
| 🔒 Domain Restriction  | Rejects queries outside selected domain          |
| 🧠 Hybrid Validation   | Keyword + LLM semantic analysis                  |
| 💬 Conversation Memory | Maintains context across turns                   |
| ⚡ Fast API             | FastAPI + Groq ultra-fast inference              |
| 🆓 Free Tier           | 14,400 requests/day, 70K tokens/min              |
| 📊 Confidence Scoring  | Transparency in domain decisions                 |
| 🔧 Multi-Domain        | AI, Finance, Medical, Law                        |
| 🎨 Clean Architecture  | SOLID + modular design                           |
| 📝 Rich Logging        | Colored logs with levels                         |
| ✅ Unit Tested          | Test coverage included                           |

---

## 🔐 Authentication

This app supports **three login methods**:

### 1. Google OAuth (Recommended)

* One-click login
* No password
* Secure and fast

### 2. Email / Password

* Traditional registration
* bcrypt hashing
* JWT-based sessions

### 3. Passwordless OTP (Google Users)

* Login without password
* 6-digit OTP via Gmail
* 10-minute expiry
* 3 attempt limit

### Authentication Flow

```
Google OAuth        Email/Password        OTP Login
     │                     │                   │
     └───────────────┬─────┴───────────────┘
                     │
               JWT Access Token
                 (7 days)
                     │
               Protected Chat API
```

---

## 🧠 How It Works

### Domain Validation Pipeline

```
User Query
   ↓
DomainGuard
   ↓
Keyword Match
   ├─ Accept
   ├─ Reject
   └─ Uncertain
        ↓
     LLM Validation
        ↓
   Final Decision
```

### LLM Provider: Groq

* ⚡ Extremely fast inference
* 🆓 Generous free tier
* 🧠 Llama 3.3 70B model
* 🔒 Privacy-focused (no training on your data)

---

## 📂 Project Structure

```
domain_chatbot/
│
├── main.py
├── app.py
├── streamlit_app.py
│
├── api/
│   ├── routes/
│   │   ├── auth.py
│   │   ├── chat.py
│   │   └── health.py
│   ├── utils/
│   │   ├── security.py
│   │   ├── otp.py
│   │   └── email.py
│   ├── schemas/
│   │   └── auth.py
│   ├── database.py
│   └── oauth.py
│
├── frontend/
│   ├── index.html
│   ├── auth.js
│   └── chat.html
│
├── core/
│   ├── chatbot.py
│   ├── domain_guard.py
│   └── prompt_engine.py
│
├── llm/
│   └── groq_client.py
│
├── config/
│   └── settings.py
│
├── tests/
│   └── test_domain_guard.py
│
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/Krishnagodhwani/domain-chatbot.git
cd domain-chatbot

python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Environment Variables

```bash
cp .env.example .env
```

```env
GROQ_API_KEY=gsk_your_key

GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_client_secret
SECRET_KEY=your_secret_key

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your_app_password
FROM_EMAIL=your-email@gmail.com
FROM_NAME=Domain Chatbot

DATABASE_URL=sqlite:///./chatbot.db
```

### 3. Run App

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

* API: [http://localhost:8000](http://localhost:8000)
* Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
* Frontend: Open `frontend/index.html`

---

## 💻 Usage

### Login

* Email + Password
* Google OAuth
* Google OTP (passwordless)

### Chat

* Ask domain-specific questions
* Context preserved
* Switch domains dynamically

---

## 🔧 Domain Configuration

### Predefined Domains

| Key                     | Name     |
| ----------------------- | -------- |
| artificial_intelligence | AI       |
| finance                 | Finance  |
| medical                 | Medicine |
| law                     | Law      |

### Switching Domain

```python
from core.chatbot import Chatbot

chatbot = Chatbot(domain_name="finance")
chatbot.switch_domain("medical")
```

---

## 📚 API Reference

### Auth Endpoints

| Endpoint                   | Method |
| -------------------------- | ------ |
| /auth/register             | POST   |
| /auth/login                | POST   |
| /auth/google/login         | GET    |
| /auth/google/callback      | GET    |
| /auth/passwordless/request | POST   |
| /auth/passwordless/verify  | POST   |
| /auth/me                   | GET    |

### OTP Example

```bash
curl -X POST http://localhost:8000/auth/passwordless/request \
-H "Content-Type: application/json" \
-d '{"email":"user@gmail.com"}'
```

---

## 🧪 Testing

```bash
pytest
pytest --cov=core --cov=api
pytest tests/test_domain_guard.py
```

---

## 🔐 Security

| Feature          | Implementation  |
| ---------------- | --------------- |
| Password Hashing | bcrypt          |
| JWT              | HS256, 7 days   |
| OTP              | 6-digit, 10 min |
| CORS             | Enabled         |
| Sanitization     | HTML escaping   |

---

## 🚀 Future Improvements

* Chat history persistence
* Multi-session chats
* User profile page
* Password reset
* Admin dashboard
* Rate limiting (Redis)
* WebSockets
* Docker deployment
* CI/CD (GitHub Actions)

---

## 📄 License

MIT License

---

## 🙏 Acknowledgments

* Groq API
* Meta Llama
* FastAPI
* Google OAuth & Gmail