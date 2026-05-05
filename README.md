# HCP CRM

HCP CRM is an AI-first CRM for logging Healthcare Professional (HCP) interactions. Instead of manually filling a long interaction form, the user describes a doctor meeting in natural language and the app uses an AI agent to extract the structured CRM fields.

The application has a split-screen workflow:

- The left side shows the interaction form with HCP details, meeting type, date, time, location, products discussed, materials, samples, sentiment, summary, and follow-up actions.
- The right side is a chat interface where the user types meeting notes, corrections, and history questions.
- The backend saves HCPs and interactions in PostgreSQL.
- The AI agent uses LangGraph and Groq to understand the user's message, fill the form, update fields, analyze sentiment, suggest next steps, and answer HCP history questions.

## Tech Stack

| Layer | Technology |
| --- | --- |
| Frontend | React 18, Redux Toolkit, Axios, CSS |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL |
| AI Agent | LangGraph |
| LLM Provider | Groq |

## Project Structure

```text
CRM/
+-- backend/
|   +-- app/
|   |   +-- api/              FastAPI routes for HCPs, interactions, and chat
|   |   +-- agents/           LangGraph AI agent
|   |   +-- db/               Database connection
|   |   +-- models/           SQLAlchemy models
|   |   +-- schemas/          Pydantic schemas
|   |   +-- main.py           FastAPI application entry point
|   +-- requirements.txt      Python dependencies
|   +-- seed.py               Sample HCP seed data
|   +-- .env.example          Example backend environment file
|
+-- frontend/
    +-- public/
    +-- src/
    |   +-- components/       React UI components
    |   +-- services/         Axios API client
    |   +-- store/            Redux store and slices
    |   +-- styles/           CSS files
    +-- package.json          Frontend scripts and dependencies
```

## Prerequisites

Install these before running the project:

- Python 3.11 or newer
- Node.js 18 or newer
- PostgreSQL 13 or newer
- A Groq API key

## How to Run

### 1. Create the PostgreSQL database

Open PowerShell and run:

```powershell
psql -U postgres -c "CREATE DATABASE hcp_crm;"
```

If `psql` is not in your PATH, use the full PostgreSQL path, for example:

```powershell
& "C:\Program Files\PostgreSQL\13\bin\psql.exe" -U postgres -c "CREATE DATABASE hcp_crm;"
```

### 2. Configure backend environment variables

Create or update `backend/.env`:

```env
DATABASE_URL=postgresql://postgres:<your-postgres-password>@localhost:5432/hcp_crm
GROQ_API_KEY=<your-groq-api-key>
```

You can use `backend/.env.example` as a starting point.

### 3. Install backend dependencies

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4. Seed sample HCP data

Run this once after creating the database:

```powershell
python seed.py
```

### 5. Start the backend

From the `backend` folder, with the virtual environment active:

```powershell
uvicorn app.main:app --reload --port 8000
```

The backend will run at:

- API: `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### 6. Install frontend dependencies

Open a second PowerShell window:

```powershell
cd frontend
npm install --legacy-peer-deps
```

### 7. Start the frontend

```powershell
npm start
```

The frontend will open at:

```text
http://localhost:3000
```

By default, the frontend sends API requests to `http://localhost:8000`. To override that, create `frontend/.env`:

```env
REACT_APP_API_URL=http://localhost:8000
```

## How to Use the App

1. Open `http://localhost:3000`.
2. Type a natural-language interaction note in the chat panel.
3. The AI fills the interaction form automatically.
4. Send another chat message to correct fields, such as `Actually the meeting was at 4 PM`.
5. Ask history questions, such as `What were my last visits with Dr. Sharma?`.
6. Click `Save Interaction` to store the final record in PostgreSQL.

Example message:

```text
Met Dr. Priya Sharma at Apollo Hospital Delhi today at 3 PM.
Discussed Cardivex trial data and Nexovast efficacy.
She was very interested and asked for brochures and samples.
```

## Main API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/hcps` | List or search HCPs |
| GET | `/api/hcps/{id}` | Get one HCP |
| GET | `/api/interactions` | List interactions |
| GET | `/api/interactions/{id}` | Get one interaction |
| POST | `/api/interactions` | Save a new interaction |
| PUT | `/api/interactions/{id}` | Update an interaction |
| DELETE | `/api/interactions/{id}` | Delete an interaction |
| POST | `/api/chat` | Send a message to the AI agent |

## Useful Commands

Backend:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd frontend
npm start
```

Build frontend:

```powershell
cd frontend
npm run build
```

## Troubleshooting

If the backend cannot connect to the database, check that PostgreSQL is running and that `DATABASE_URL` in `backend/.env` has the correct username, password, host, port, and database name.

If AI responses are empty or generic, check that `GROQ_API_KEY` is set correctly in `backend/.env`.

If frontend requests fail, make sure the backend is running on `http://localhost:8000`.

If `npm install` fails because of peer dependency conflicts, retry with:

```powershell
npm install --legacy-peer-deps
```

If the frontend reports an `ajv` module error, run:

```powershell
npm install --save-dev ajv@8 --legacy-peer-deps
```
