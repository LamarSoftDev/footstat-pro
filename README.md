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