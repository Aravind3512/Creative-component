# Upload SafeRev to the SC CC 1 GitLab repository

The GitLab project already has `Backend`, `Documents`, and `Frontend` directories and its own
`main` history. Clone that project first, then add this self-contained Streamlit workspace on a
new branch. Do not force-push the local `main` branch over the GitLab project.

## Before copying

1. Connect to the network or VPN that resolves `git.las.iastate.edu`.
2. In GitLab, use **Code** to confirm the HTTPS clone URL and that you can create a branch.
   With SSO, GitLab may require a personal access token with `write_repository` for HTTPS Git.
   Enter it at Git's password prompt; never put it in a URL or file.
3. Check whether `Backend/SafeRev` already exists. If it does, inspect it and choose a different
   destination or merge its work deliberately before copying.

## Copy the verified workspace

Run these commands in a terminal. The first path points to the current local code directory.

```bash
SAFEREV_SOURCE="/Users/aravindadari/Documents/Codex/2026-09-20/i-a"
git clone https://git.las.iastate.edu/SeniorDesignComS/2026fall/599/sc_cc_1.git
cd sc_cc_1
git switch -c codex/saferev-week6
if [ -e Backend/SafeRev ]; then echo "Backend/SafeRev already exists; inspect it first."; exit 1; fi
mkdir -p Backend/SafeRev
rsync -a \
  --exclude='.git/' --exclude='.venv/' --exclude='__pycache__/' \
  --exclude='.pytest_cache/' --exclude='.mypy_cache/' --exclude='.ruff_cache/' \
  --exclude='.DS_Store' --exclude='*.egg-info/' --exclude='.env*' \
  --exclude='.streamlit/secrets.toml' \
  --exclude='data/raw/' --exclude='data/saferev.db' \
  "$SAFEREV_SOURCE/" Backend/SafeRev/
```

The copy includes application code, tests, `pyproject.toml`, the fixture, README, and Week 6
reports and evidence in `outputs/`. It excludes the local database, downloaded feed captures,
virtual environment, caches, and macOS metadata.

## Verify and publish the branch

```bash
cd Backend/SafeRev
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m compileall -q src app.py
ruff check .
mypy src
pytest -q
cd ../..
git status --short
git add Backend/SafeRev
git diff --cached --check
git diff --cached --stat
git commit -m "Add SafeRev Week 6 workspace"
git push -u origin codex/saferev-week6
```

Inspect `git diff --cached --stat` before the commit. Open a merge request from the pushed branch
to `main` so teammates can review it. The four Week 6 research tools use controlled examples;
live source fetching and Ollama inference require their external services and were not included
in the current offline test run.
