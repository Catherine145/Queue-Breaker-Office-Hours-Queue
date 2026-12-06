# Free deployment

The app runs on a free Render web service. Use a free PostgreSQL database from Neon so the
queue survives restarts. Everything below is free; no credit card is required for the free
tiers at the time of writing.

## Option A — Render + Neon (permanent link)

### 1. Create the database

1. Sign up at <https://neon.tech>.
2. Create a project and copy the connection string. It looks like
   `postgresql://user:password@host/dbname?sslmode=require`.
3. Keep it for step 3.

### 2. Push the code to GitHub

```powershell
git init
git add .
git commit -m "Office Hours Queue"
git branch -M main
git remote add origin <your-repo-url>
git push -u origin main
```

### 3. Create the Render service

1. Sign up at <https://render.com> with GitHub.
2. Choose **New → Blueprint** and select the repository.
3. Render reads `render.yaml` and creates a free web service.
4. When it asks for `DATABASE_URL`, paste the Neon connection string.
5. Deploy. The first build takes a few minutes.

The public link is shown at the top of the Render service, for example
`https://office-hours-queue.onrender.com`.

### 4. Add demo data (optional)

Run the seed from your machine against the same database:

```powershell
$env:DATABASE_URL = "postgresql://user:password@host/dbname?sslmode=require"
.\.venv\Scripts\python.exe seed.py --reset
Remove-Item Env:DATABASE_URL
```

Or skip this and create a session from the home page.

### Notes

- Free Render services sleep after inactivity. The first request after a sleep can take
  30–60 seconds.
- Without `DATABASE_URL`, the app uses SQLite inside the container and data resets on every
  deploy. That is fine for a quick demo, not for real use.
- Set a strong `SECRET_KEY`; Render generates one from `render.yaml`.

## Option B — PythonAnywhere (permanent link, SQLite)

1. Sign up at <https://www.pythonanywhere.com> (free tier).
2. Open a Bash console and clone or upload the project.
3. Create the virtual environment and install:
   `pip install -r requirements.txt`
4. Go to **Web → Add a new web app → Flask → Python 3.12**.
5. Set the source directory to the project folder and the working directory to the same
   folder.
6. Edit the WSGI file so it contains:

   ```python
   import sys
   sys.path.insert(0, "/home/<username>/office-hours-queue")
   from wsgi import app as application
   ```

7. Set `SECRET_KEY` in the WSGI file before the import, or in the web app environment.
8. Reload the web app. The link is `https://<username>.pythonanywhere.com`.

SQLite is stored in the project's `instance/` folder and survives reloads. Free accounts
sleep only when idle for a long time.

## Option C — temporary link from this machine

```powershell
.\scripts\share.ps1
```

The script starts Flask on port 5000 and a free Cloudflare quick tunnel, then prints an
`https://...trycloudflare.com` link. The link stops working when the window closes, so use
it for a demo, not for submission.

## Check the deployment

- Open `/healthz`; it returns `{"status":"ok"}`.
- Open the home page and create a session.
- Join from a phone, then call the student from the instructor page.
- Check that the wait estimate is `position × average minutes`.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `psycopg` import error | Run `pip install -r requirements.txt` again. |
| Database connection error | Add `?sslmode=require` to the Neon URL. |
| App sleeps on Render | Open the link once before the demo. |
| Tunnel link does not open | Keep the `share.ps1` window open and check port 5000. |
