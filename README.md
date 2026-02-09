# AI Gateway

An all-in-one AI gateway that supports multi-provider model aggregation, automatic fallback, retry-on-failure, request logging, and API key management.

## Features

- **Unified API**: Compatible with the OpenAI format (`POST /v1/chat/completions`).
- **High availability**: Supports primary/backup model routing and automatically handles upstream failures.
- **Retry policy**: Exponential backoff retries.
- **Audit logging**: Records request prompts, responses, and latency into a SQLite database.
- **Admin UI**: Vue 3 + Element Plus for key management, provider configuration, and log viewing.

## Project Structure

```
ai_gateway/
├── backend/            # FastAPI backend
│   ├── app/
│   │   ├── main.py     # Entry point
│   │   ├── models.py   # DB models
│   │   ├── routers/    # API routes
│   │   └── services/   # Business logic
│   └── requirements.txt
├── frontend/           # Vue 3 frontend
│   ├── src/
│   │   ├── views/      # Page components
│   │   └── ...
│   └── package.json
└── data/               # Database storage directory
```

## Quick Start

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```
The backend will run at `http://localhost:8000`.
API docs: `http://localhost:8000/docs`.

### 2. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```
The frontend will run at `http://localhost:5173`.

## Usage Guide

1. Open the admin UI.
2. Go to **Providers** and add an upstream AI provider (e.g., OpenAI). Fill in the Base URL and API Key.
3. In **Providers**, configure **Model Routing Config** to map models.
   - Example: Virtual Model: `gpt-4`, Real Model: `gpt-4-0613`, Provider: OpenAI, Priority: 0.
   - Add a second provider as a backup with Priority set to 1.
4. Go to **Gateway Keys** and create a new API key for clients.
5. Use the gateway key to call `http://localhost:8000/v1/chat/completions`.
