# SkillSwap Prototype (Flask + SQLite)

This is a small prototype of SkillSwap designed to be easy to run locally.

## Run locally
1. Create a virtualenv, install requirements:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Start the app:
   ```bash
   python app.py
   ```
3. Endpoints:
   - POST /register  {email,password,name,skills_teach,skills_learn,location}
   - POST /login     {email,password}
   - GET /users      (list users)
   - GET /matches/<user_id>

The app will auto-seed sample users on first run.
