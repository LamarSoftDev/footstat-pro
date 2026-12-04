# FootStat Pro ⚽

Full-stack football analytics, roster management, and AI-powered scouting platform built with **Flask**, **SQLAlchemy**, **MariaDB/MySQL**, and the **Google Gemini API**.

## Overview

FootStat Pro centralizes player performance metrics, training logs, medical/injury tracking, and automated AI scouting evaluations into a single web application designed for coaches, analysts, and technical staff.

## Key Features

- **Role-Based Authentication:** Secure user login and session management via Flask-Login.
- **Roster & Team Management:** Create teams, manage player profiles, and track squad availability.
- **Performance & Training Logs:** Record match statistics, training sessions, and player workload/soreness metrics.
- **Medical & Injury Tracking:** Log and update player injury status, recovery timelines, and risk indicators.
- **AI Scouting & Analytics (Google Gemini):** Generate automated player evaluations, performance insights, and custom scouting reports.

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