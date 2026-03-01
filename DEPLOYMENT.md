# Step-by-step: Local build + GitHub + Render + Netlify

## 0) Prereqs (your laptop)
- Git installed
- Node 18+ installed
- Python 3.11+ installed

## 1) Local run (sanity check before deploying)

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # mac/linux
# .venv\Scripts\activate  # windows powershell
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Test:
- Open http://localhost:8000/health  -> should show {"ok": true}

### Frontend
Open a new terminal:
```bash
cd frontend
npm install
# create a local env file:
echo "VITE_API_BASE=http://localhost:8000" > .env
npm run dev
```

Open the Vite URL printed (usually http://localhost:5173).
Click **Generate schedule** — you should see a result JSON appear.

---

## 2) Push to GitHub (fixes “repo is empty”)

From repo root:
```bash
git init
git add .
git commit -m "Initial scheduler scaffold"
git branch -M main
git remote add origin <YOUR_GITHUB_REPO_URL>
git push -u origin main
```

---

## 3) Deploy Backend to Render

### Option A (recommended): Render Blueprint (uses backend/render.yaml)
1. Go to Render → New → **Blueprint**
2. Select your GitHub repo
3. Render reads `backend/render.yaml` and creates a service
4. When deployed, copy your public URL, e.g.:
   `https://kea-scheduler-api.onrender.com`

Sanity check:
- Visit `https://<your-render-url>/health` in browser

---

## 4) Deploy Frontend to Netlify

1. Netlify → Add new site → **Import from Git**
2. Pick your GitHub repo
3. Build settings:
   - Base directory: `frontend`
   - Build command: `npm run build`
   - Publish directory: `dist`

4. Add environment variable (Site settings → Build & deploy → Environment):
   - `VITE_API_BASE` = `https://<your-render-url>`

5. Redeploy site.

Sanity check:
- Load the Netlify URL
- Click Generate schedule; it should call Render and return JSON.

---

## 5) Common fixes

### Netlify build error: "npm ci requires a lockfile"
Run locally once to generate lockfile, then commit it:
```bash
cd frontend
npm install
git add package-lock.json
git commit -m "Add lockfile"
git push
```
Then redeploy.

### CORS errors
In backend/app/main.py, replace allow_origins ["*"] with your Netlify domain:
```py
allow_origins=["https://<your-site>.netlify.app"]
```
Commit + push; Render redeploys automatically.

### Render says “repo is empty”
You didn’t commit/push yet. Do Section 2.

---

## 6) Where to plug in your real preference sheets
Right now the frontend is a JSON paste box.

Next step is adding:
- frontend: upload CSV/XLSX
- backend: parse into GenerateRequest

When you’re ready, paste the header row / sample export and we’ll build the importer.
