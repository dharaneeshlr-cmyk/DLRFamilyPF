# Family Portfolio — Flask + PostgreSQL

A live portfolio tracker with PostgreSQL persistence, deployable to Render.

## Project Structure

```
portfolio/
├── app.py              # Flask app + all API routes
├── templates/
│   └── index.html      # Full frontend (charts, editable table)
├── requirements.txt
├── Procfile            # Gunicorn start command
├── render.yaml         # One-click Render deploy config
└── .gitignore
```

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/holdings` | Fetch all rows |
| POST | `/api/holdings` | Create a new holding |
| PUT | `/api/holdings/<id>` | Update one holding |
| DELETE | `/api/holdings/<id>` | Delete a holding |
| PUT | `/api/holdings/bulk` | Bulk update multiple rows |

---

## Local Development

### 1. Prerequisites
- Python 3.11+
- PostgreSQL running locally

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create a local PostgreSQL database
```bash
createdb portfolio
```

### 5. Set environment variable
```bash
export DATABASE_URL=postgresql://localhost/portfolio
```

### 6. Run the app
```bash
python app.py
```

Open http://localhost:5000

---

## Deploy to Render (Free Tier)

### Option A — One-click via render.yaml (recommended)

1. Push this folder to a GitHub repo
2. Go to https://dashboard.render.com
3. Click **New → Blueprint**
4. Connect your GitHub repo
5. Render reads `render.yaml` and automatically:
   - Creates a **PostgreSQL** database (`portfolio-db`)
   - Creates a **Web Service** (`family-portfolio`)
   - Wires `DATABASE_URL` between them
6. Click **Apply** — done! 🎉

### Option B — Manual setup

#### Step 1: Create PostgreSQL on Render
1. Render Dashboard → **New → PostgreSQL**
2. Name: `portfolio-db`, Plan: Free
3. Click **Create Database**
4. Copy the **Internal Database URL**

#### Step 2: Create Web Service
1. Render Dashboard → **New → Web Service**
2. Connect your GitHub repo
3. Settings:
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2`
4. Add Environment Variable:
   - Key: `DATABASE_URL`
   - Value: paste the Internal Database URL from Step 1
5. Click **Create Web Service**

#### Step 3: Done
- Render auto-deploys on every `git push`
- Database tables are created automatically on first boot
- Seed data is inserted if the table is empty

---

## Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://user:pass@host/dbname` |
| `PORT` | Port (auto-set by Render) | `10000` |

---

## Notes
- The free Render PostgreSQL database expires after **90 days** — upgrade to paid to keep it
- The free web service **spins down** after 15 min of inactivity (cold start ~30s)
- All edits in the UI are auto-saved to the DB with a 600ms debounce
