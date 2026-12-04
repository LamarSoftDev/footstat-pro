# FootStat Pro ⚽

Full-stack sports analytics and scouting platform built with **Flask**, **SQLAlchemy**, **MariaDB**, **Docker**, and **Google Gemini AI**.

## Overview

FootStat Pro helps coaches, scouts, and team managers evaluate player performance through centralized roster management, match statistics, injury tracking, and automated AI scouting evaluations.

## Key Features

- **Role-Based Authentication:** Secure user login and session management via Flask-Login.
- **Roster & Team Management:** Create teams, manage player profiles, and track squad availability.
- **Match & Training Analytics:** Record match statistics, training sessions, and player workload metrics.
- **Medical & Injury Tracking:** Log and update player injury status, recovery timelines, and risk indicators.
- **AI Scouting Reports (Google Gemini):** Generate automated player evaluations, performance insights, and custom scouting reports.
- **Containerized Deployment:** Production-ready deployment behind Nginx Proxy Manager and Portainer.

## Architecture & Project Structure

```text
footstat-pro/
├── app/
│   ├── __init__.py         # Route registration
│   └── models.py           # SQLAlchemy database models
├── routes/
│   ├── ai.py               # Gemini AI scouting & analytics endpoints
│   ├── auth.py             # Authentication & session routes
│   ├── main.py             # Dashboard & overview routes
│   ├── medical.py          # Injury & medical record routes
│   ├── performance.py      # Match & training performance routes
│   └── players.py          # Player & team management routes
├── templates/              # Jinja2 HTML templates organized by domain
│   ├── analytics/
│   ├── auth/
│   ├── players/
│   ├── teams/
│   └── index.html
├── static/                 # CSS, JavaScript, and image assets
├── docs/
│   ├── screenshots/        # Application UI screenshots
│   └── architecture/       # System diagrams
├── extensions.py           # Flask, SQLAlchemy, LoginManager & Gemini setup
├── run.py                  # Application entry point
├── requirements.txt        # Python dependencies
└── .env.example            # Environment variable template
```

## Technology Stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login
- **Database:** MariaDB / MySQL
- **AI Integration:** Google Gemini API (`gemini-2.5-flash`)
- **Frontend:** HTML5, CSS3, JavaScript, Jinja2
- **Infrastructure:** Docker, Portainer, Nginx Proxy Manager

## Local Setup

1. **Clone the repository**
   ```bash
   git clone [https://github.com/LamarSoftDev/footstat-pro.git](https://github.com/LamarSoftDev/footstat-pro.git)
   cd footstat-pro
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Update `.env` with your `GEMINI_API_KEY`, `SECRET_KEY`, and `DATABASE_URL`.

5. **Run the application**
   ```bash
   python run.py
   ```

## Screenshots

| Command Center | Squad Dashboard |
| :---: | :---: |
| ![Command Center](docs/screenshots/Command%20Center.png) | ![Squad Dashboard](docs/screenshots/Squad%20Dashboard.png) |

| Log Training Session | Log Medical Check |
| :---: | :---: |
| ![Log Training Session](docs/screenshots/Log%20Training%20Session.png) | ![Log Medical Check](docs/screenshots/Log%20Medical%20Check.png) |

## Status

Active development and enhancement.

## Author

**Greg Lamar**  
Software Engineer | IT Support Specialist  
- GitHub: [@LamarSoftDev](https://github.com/LamarSoftDev)
- LinkedIn: [linkedin.com/in/lamarjr11](https://linkedin.com/in/lamarjr11)
