# Harmonic Horizon — Self-Hosted Expense Tracker

A beautiful, lightweight, self-hosted expense tracker that runs in a single Docker container.

![Dashboard Preview](https://via.placeholder.com/800x400?text=Dashboard+Preview)

## Features

- **Bank Statement Parsing**: Drag & drop PDF or CSV statements.
- **Auto-Categorization**: Smart keyword matching to categorize transactions (e.g., "Swiggy" → Food).
- **Interactive Dashboard**: Track monthly spending, trends, and top merchants.
- **Lightweight**: Uses <300MB RAM.
- **Privacy Focused**: Self-hosted, your data stays with you.

## Tech Stack

- **Backend**: Python (FastAPI), SQLAlchemy (Async), pdfplumber
- **Frontend**: Vanilla JS, CSS (Dark Mode), Chart.js
- **Database**: PostgreSQL (External)
- **Deployment**: Docker

## Prerequisites

- Docker & Docker Compose
- A PostgreSQL database

## Quick Start

1. **Clone the repository** (or download the files).

2. **Configure Environment**:
   Copy `.env.example` to `.env` and update your database credentials:
   ```bash
   cp .env.example .env
   ```
   Edit `.env`:
   ```ini
   DATABASE_URL=postgresql+asyncpg://your_user:your_password@your_host:5432/expenses
   ```
   *Note: If your PostgreSQL is running on the host machine, use `host.docker.internal` as the host in Docker.*

3. **Run with Docker**:
   ```bash
   docker-compose up -d --build
   ```

4. **Access the App**:
   Open [http://localhost:8000](http://localhost:8000) in your browser.

## Manual Setup (Development)

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

3. Run the server:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

## Statement Support

- **CSV**: Detects common columns (Date, Description, Amount, Debit/Credit).
- **PDF**: Uses `pdfplumber` to extract tables and text lines. Works best with standard bank statement formats.

## License

MIT
