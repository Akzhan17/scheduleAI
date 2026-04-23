# AI Schedule Generator

Production-ready MVP for schools and colleges. The system lets an admin manage teachers, groups, and rooms, generate a conflict-free timetable with OR-Tools, and review the weekly schedule in a React dashboard.

## Stack

- Backend: FastAPI, PostgreSQL, SQLAlchemy, OR-Tools, python-dotenv, Uvicorn
- Frontend: React, Vite, Axios, TailwindCSS, React Router
- Deploy: Railway for backend, InfinityFree for static frontend

## Monorepo Structure

```text
schedule-ai/
├── backend/
│   ├── app/
│   ├── db/
│   ├── models/
│   ├── routes/
│   ├── scheduler_engine/
│   ├── services/
│   ├── .env.example
│   ├── main.py
│   ├── Procfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
└── README.md
```

## Features

- Teachers, groups, and rooms CRUD
- OR-Tools schedule generation with:
  - no teacher overlap
  - no group overlap
  - room capacity and room overlap constraints
  - max lessons per day for teachers and groups
  - compact timetable objective to reduce empty gaps
- Weekly timetable JSON API
- React dashboard with:
  - dashboard overview
  - teachers management
  - groups management
  - rooms management
  - weekly schedule grid
  - filters by group and teacher
  - color-coded lessons
- Railway-ready backend and InfinityFree-ready static frontend
- CORS configured for development and production

## Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

### Example `.env`

```env
APP_ENV=development
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/schedule_ai
FRONTEND_URL=https://frontend-domain.infinityfreeapp.com
DEFAULT_SLOTS_PER_DAY=6
DEFAULT_WORKING_DAYS=5
```

### CORS behavior

- Development: accepts local frontend and any dev origin via regex to avoid CORS blocking during testing
- Production: only allows the configured frontend domain

Core middleware:

```python
CORSMiddleware(
    allow_origins=[
        "http://localhost:5173",
        "https://frontend-domain.infinityfreeapp.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Production API URL

The frontend uses:

```js
// frontend/src/api/client.js
https://<railway-backend-url>.railway.app
```

You can override it with:

```bash
VITE_API_URL=https://your-real-railway-backend.railway.app
```

## Data Model

### Teacher

```json
{
  "name": "Jane Carter",
  "subject": "Mathematics",
  "max_lessons_per_day": 4
}
```

### Group

```json
{
  "name": "CS-101",
  "size": 28,
  "max_lessons_per_day": 5,
  "required_lessons": {
    "Mathematics": 4,
    "Physics": 3,
    "English": 2
  }
}
```

### Room

```json
{
  "name": "A-101",
  "capacity": 30
}
```

## API Endpoints

### Required endpoints

- `POST /teachers`
- `POST /groups`
- `POST /rooms`
- `POST /schedule/generate`
- `GET /schedule/{group_id}`
- `GET /schedule`

### Extra CRUD endpoints

- `GET /teachers`
- `PUT /teachers/{teacher_id}`
- `DELETE /teachers/{teacher_id}`
- `GET /groups`
- `PUT /groups/{group_id}`
- `DELETE /groups/{group_id}`
- `GET /rooms`
- `PUT /rooms/{room_id}`
- `DELETE /rooms/{room_id}`

## Example API Responses

### `POST /teachers`

```json
{
  "id": 1,
  "name": "Jane Carter",
  "subject": "Mathematics",
  "max_lessons_per_day": 4
}
```

### `POST /groups`

```json
{
  "id": 1,
  "name": "CS-101",
  "size": 28,
  "max_lessons_per_day": 5,
  "required_lessons": {
    "Mathematics": 4,
    "Physics": 3
  }
}
```

### `POST /rooms`

```json
{
  "id": 1,
  "name": "A-101",
  "capacity": 30
}
```

### `POST /schedule/generate`

```json
{
  "message": "Schedule generated successfully.",
  "generated_at": "2026-04-23T10:00:00Z",
  "total_entries": 7,
  "groups": [
    {
      "group_id": 1,
      "group_name": "CS-101",
      "days": [
        {
          "day_index": 0,
          "day_name": "Monday",
          "lessons": [
            {
              "id": 1,
              "day_index": 0,
              "day_name": "Monday",
              "slot_index": 0,
              "subject": "Mathematics",
              "group_id": 1,
              "group_name": "CS-101",
              "teacher_id": 1,
              "teacher_name": "Jane Carter",
              "room_id": 1,
              "room_name": "A-101"
            }
          ]
        }
      ]
    }
  ]
}
```

### `GET /schedule/1`

```json
{
  "group_id": 1,
  "group_name": "CS-101",
  "days": [
    {
      "day_index": 0,
      "day_name": "Monday",
      "lessons": [
        {
          "id": 1,
          "day_index": 0,
          "day_name": "Monday",
          "slot_index": 0,
          "subject": "Mathematics",
          "group_id": 1,
          "group_name": "CS-101",
          "teacher_id": 1,
          "teacher_name": "Jane Carter",
          "room_id": 1,
          "room_name": "A-101"
        }
      ]
    }
  ]
}
```

## Scheduler Rules

The OR-Tools engine enforces:

- one teacher cannot teach two lessons in the same slot
- one group cannot attend two lessons in the same slot
- one room cannot host two lessons in the same slot
- room capacity must be greater than or equal to group size
- group and teacher daily lesson limits are respected
- objective minimizes later slots to produce more compact days and fewer gaps

## Railway Backend Deploy

### 1. Push the monorepo to GitHub

```bash
git init
git add .
git commit -m "init schedule ai"
git remote add origin <github-url>
git branch -M main
git push -u origin main
```

### 2. Create the Railway service

1. Open Railway and create a new project.
2. Connect your GitHub repository.
3. Choose the `backend` folder as the service root.
4. Add a PostgreSQL database in Railway.
5. Set environment variables:

```env
DATABASE_URL=postgresql+psycopg://...
APP_ENV=production
FRONTEND_URL=https://your-infinityfree-site.infinityfreeapp.com
```

6. Use the start command:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

7. Deploy and copy the generated Railway public URL.

### Railway with Dockerfile

If you prefer Docker deployment on Railway, the backend already includes:

```text
backend/Dockerfile
backend/.dockerignore
```

In that case, point Railway to the `backend` folder and let it build from the included Dockerfile.

## InfinityFree Frontend Deploy

1. Open `frontend/src/api/client.js` or set `VITE_API_URL` before build.
2. Install and build:

```bash
cd frontend
npm install
npm run build
```

3. Upload the contents of `frontend/dist/` to InfinityFree using the file manager or FTP.
4. Make sure the InfinityFree site URL matches the backend `FRONTEND_URL` value.

## Production Checklist

- Backend `DATABASE_URL` points to Railway PostgreSQL
- Backend `APP_ENV=production`
- Backend `FRONTEND_URL` matches the InfinityFree domain exactly
- Frontend `VITE_API_URL` points to Railway
- Backend and frontend are deployed from the same monorepo

## Notes

- The backend creates tables automatically on startup for MVP simplicity.
- Group lesson demand is defined by `required_lessons`.
- Each teacher is mapped to one subject. If a group requires a subject without a matching teacher, generation returns a validation error.
