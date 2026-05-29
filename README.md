# 🎮 GameMind – Personalized Game Recommendation System

A full-stack ML project with a cyberpunk-themed UI, login system, and hybrid recommendation engine.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

### 4. Demo Login
- **Username:** `demo`
- **Password:** `demo123`

---

## 🤖 ML Architecture

### Content-Based Filtering
- **TF-IDF Vectorizer** on game genres, tags, and descriptions
- **Cosine Similarity Matrix** to find similar games
- N-gram range (1,2) to capture phrases like "open world", "boss fights"

### Collaborative Filtering
- **User rating matrix** built from explicit ratings (1-5 stars)
- Weighted by rating score (highly rated games preferred)

### Hybrid Recommendation
- Combines content similarity + user rating history
- Falls back to **popularity-based** (votes × rating) for new users

### Trending Algorithm
- **Bayesian Average**: `(v/(v+m)) * R + (m/(v+m)) * C`
  - `v` = number of votes, `R` = game rating, `C` = mean rating, `m` = confidence threshold
- Prevents low-vote games from ranking unfairly high

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 Auth System | Register/Login with hashed passwords (SHA-256) |
| 🎮 Browse 20+ Games | Filter by genre, search by title/tags |
| 🤖 AI Recommendations | ML-powered personalised picks |
| ⭐ Rating System | Rate games 1-5 stars; model learns from this |
| 🔥 Trending | Bayesian-ranked popular games |
| 🧩 Similar Games | Content similarity for each game |
| 👤 Profile Page | Genre breakdown chart, stats |
| ❤️ Wishlist | Like games to influence recommendations |
| 💡 Explanations | Each recommendation includes a reason |
| 📊 Preference Tuning | Mood, Platform, Genre filters for recs |

---

## 📁 Project Structure

```
game_recommender/
├── app.py              # Flask routes
├── ml_engine.py        # ML recommendation engine
├── auth.py             # Authentication manager
├── requirements.txt
├── data/
│   ├── games.json      # Game catalogue (auto-generated)
│   ├── ratings.json    # User ratings (auto-generated)
│   └── users.json      # User accounts (auto-generated)
└── templates/
    ├── login.html      # Login/Register page
    └── dashboard.html  # Main app dashboard
```

---

## 🛠 Tech Stack

- **Backend:** Python, Flask
- **ML:** scikit-learn (TF-IDF, Cosine Similarity, MinMaxScaler)
- **Data:** NumPy, Pandas
- **Auth:** SHA-256 password hashing
- **Frontend:** Vanilla HTML/CSS/JS (no framework needed)
- **Storage:** JSON files (no database needed)

---

## 📖 How the ML Works (Step by Step)

1. **Game Corpus:** Each game has genres, tags, and description
2. **TF-IDF:** Converts text to weighted feature vectors
3. **Cosine Similarity:** Computes pairwise similarity between all games
4. **User Seeds:** From liked games + high-rated games (≥4 stars)
5. **Aggregation:** Sum similarity scores across all seed games
6. **Filtering:** Apply user preferences (genre, mood, platform)
7. **Scoring:** MinMaxScaler normalises scores to 0-10 range
8. **Output:** Top 12 recommendations with explanations

---

## ❗ Troubleshooting 404 errors

Common causes and quick fixes when you see "404 Not Found" after running `python app.py`:

1. Missing root route
- Ensure your Flask app defines a route for '/' or redirects to a page that exists (e.g., login or dashboard).

2. Missing templates or wrong template folder
- Verify the `templates/` directory exists and contains `login.html` and/or `dashboard.html`.
- If your app sets a custom templates path, ensure it matches the actual folder name.

3. Running from the wrong working directory or path issues
- Run `python app.py` from the project root (the folder that contains app.py).
- Avoid spaces in the project path (rename `game_recommender .1` → `game_recommender_1`) as they can cause confusing path issues.

4. Helpful debugging
- Start with debug mode to get detailed logs:
  - `if __name__ == '__main__': app.run(debug=True)`

Minimal example patches to fix 404 quickly:

- Add or confirm a root route in app.py (example):

```python
# example snippet for app.py
from flask import Flask, render_template, redirect

# Ensure template_folder points to your templates directory if nonstandard
app = Flask(__name__, template_folder='templates')

@app.route('/')
def index():
    # Change to 'login.html' or 'dashboard.html' depending on your app
    return render_template('login.html')

# ...existing code...

if __name__ == '__main__':
    # run from project root; debug=True shows routing logs
    app.run(debug=True, host='127.0.0.1', port=5000)
```

- Create a minimal template to verify templates load (save as templates/login.html):

```html
<!-- example snippet for templates/login.html -->
<!doctype html>
<html>
  <head><meta charset="utf-8"><title>Login</title></head>
  <body>
    <h1>Login page (test)</h1>
    <!-- Replace with your real login form -->
  </body>
</html>
```

5. How to verify
- Start the app and watch the terminal for route listing and errors.
- Open http://localhost:5000/ and check the browser devtools network tab to see which path returns 404.
- If a specific route (e.g., /dashboard) returns 404, add that route or change the redirect/URL in your templates.

If these steps don't resolve the 404, share the contents of your app.py and the templates folder listing and I will provide a minimal patch you can paste into those files.

---

## 🧩 Quick-fix: pasteable bash to create minimal app + run

If you see 404s or templates missing, paste the following into your terminal. It will create a minimal app.py and two templates, install dependencies, and start the server.

```bash
# Paste everything below into your shell

# change to project dir (handles the space in the folder name)
cd "/Users/prajwal/Downloads/game_recommender .1" || { echo "cd failed"; exit 1; }

# create minimal Flask app (overwrites only if file missing)
if [ ! -f app.py ]; then
cat > app.py <<'PY'
# minimal app.py
import os
from flask import Flask, render_template, redirect, url_for

TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), 'templates')
app = Flask(__name__, template_folder=TEMPLATE_DIR)

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
PY
else
  echo "app.py exists — skipping creation"
fi

# ensure templates exist
mkdir -p templates

if [ ! -f templates/login.html ]; then
cat > templates/login.html <<'HTML'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Login - GameMind</title></head>
<body>
  <h1>Login (test)</h1>
  <form action="/dashboard" method="get">
    <label>Username: <input name="username" value="demo"></label><br>
    <label>Password: <input type="password" name="password" value="demo123"></label><br>
    <button type="submit">Sign in</button>
  </form>
</body>
</html>
HTML
else
  echo "templates/login.html exists — skipping creation"
fi

if [ ! -f templates/dashboard.html ]; then
cat > templates/dashboard.html <<'HTML'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Dashboard - GameMind</title></head>
<body>
  <h1>Dashboard (test)</h1>
  <p>App is running and serving templates correctly.</p>
  <a href="/login">Back to login</a>
</body>
</html>
HTML
else
  echo "templates/dashboard.html exists — skipping creation"
fi

# install dependencies
if [ -f requirements.txt ]; then
  python -m pip install -r requirements.txt
else
  python -m pip install flask
fi

# run the app
python app.py
```

## ▶️ Run in terminal (copy‑paste)

Quick one-liner (paste as a single line):

```bash
# one-liner: change dir, install deps if present, run app
cd "/Users/prajwal/Downloads/game_recommender .1" && (python -m pip install -r requirements.txt 2>/dev/null || python -m pip install flask) && python app.py
```

Readable script (paste multiple lines):

```bash
# change to project directory (handles the space in the name)
cd "/Users/prajwal/Downloads/game_recommender .1" || { echo "failed to cd into project dir"; exit 1; }

# install dependencies if requirements.txt exists, otherwise install Flask
if [ -f requirements.txt ]; then
  python -m pip install -r requirements.txt
else
  python -m pip install flask
fi

# run the app
python app.py
```

## 📤 Push this project to GitHub

Pick one of the methods below and run the commands in a terminal.

Note: handle the space in the folder name by quoting the path.

cd "/Users/prajwal/Downloads/game_recommender .1" || { echo "cd failed"; exit 1; }

Option A — SSH (recommended if you have SSH keys set up)
```bash
# set remote and push (create repo on GitHub first)
git init
git add .
git commit -m "Initial commit"
git remote add origin git@github.com:prajwal377g/mlproject.git
git branch -M main
git push -u origin main
```

Option B — HTTPS (interactive username/password or PAT)
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/prajwal377g/mlproject.git
git branch -M main
# This will prompt for your GitHub username and password / personal access token
git push -u origin main
```

Option C — HTTPS with token from environment (safe for scripts)
```bash
# In your shell set GITHUB_TOKEN (export GITHUB_TOKEN="ghp_...") beforehand.
# Then run:
git init
git add .
git commit -m "Initial commit"
# Push using token from env without embedding it into the file
git branch -M main
git push https://$GITHUB_TOKEN@github.com/prajwal377g/mlproject.git main -u
```

Quick one-liner (tries interactive HTTPS if no token):
```bash
cd "/Users/prajwal/Downloads/game_recommender .1" && git init && git add . && git commit -m "Initial commit" && git branch -M main && ( [ -n "$GITHUB_TOKEN" ] && git push https://$GITHUB_TOKEN@github.com/prajwal377g/mlproject.git main -u || git remote add origin https://github.com/prajwal377g/mlproject.git && git push -u origin main )
```

Troubleshooting
- If push fails with "remote: Repository not found", make sure the GitHub repo exists and you have push permission.
- For authentication errors use a Personal Access Token (scopes: repo) instead of password.
- To use SSH, ensure your public key is added to GitHub (https://github.com/settings/keys).
- If you want, paste the exact terminal output and I will diagnose.

---

## 🧩 Fix "origin already exists" or 403 permission errors

If you see "remote origin already exists" or a 403 / "Permission denied" error when pushing, run these commands from the project root (quote the path because it contains a space):

1) Inspect remotes and current git user
```bash
# filepath: /Users/prajwal/Downloads/game_recommender .1/README.md
cd "/Users/prajwal/Downloads/game_recommender .1" || exit 1
git remote -v
git config --get user.name
git config --get user.email
```

2) If origin points to the wrong repo (e.g. ML-Project vs mlproject) replace the URL (preferred) or remove+add:
```bash
# change origin URL (SSH recommended)
git remote set-url origin git@github.com:prajwal377g/mlproject.git

# OR remove and re-add origin (HTTPS)
git remote remove origin
git remote add origin https://github.com/prajwal377g/mlproject.git
```

3) Clear cached HTTPS credentials (macOS / osxkeychain example). On other platforms clear your credential manager or remove saved GitHub credentials.
```bash
# macOS keychain helper
printf "protocol=https\nhost=github.com\n" | git credential-osxkeychain erase

# generic reject (works with many helpers)
git credential reject <<'EOF'
protocol=https
host=github.com
EOF
```

4) Test SSH auth (if using SSH):
```bash
ssh -T git@github.com
# expected: "Hi <your-username>! You've successfully authenticated, but GitHub does not provide shell access."
```

5) Push using SSH (safer) or HTTPS with a token:
```bash
# push with SSH (after set-url to git@github.com:...):
git branch -M main
git push -u origin main

# OR push with Personal Access Token (set in env to avoid leaking)
# export GITHUB_TOKEN="ghp_xxx..."
git push https://$GITHUB_TOKEN@github.com/prajwal377g/mlproject.git main -u
```

6) Quick diagnosis if the push fails with another account (example shows raneshgoutham01):
- The credential helper is supplying the wrong GitHub account. Clear saved credentials (step 3) and try push again — Git will prompt for the correct credentials.
- Or switch to SSH (step 2 + 4) which uses your SSH key (ensure key is added in GitHub settings).

If you want, run these commands and paste outputs of:
- git remote -v
- ssh -T git@github.com
- the git push error trace

and I will provide the exact command(s) to fix the remote and push safely.
