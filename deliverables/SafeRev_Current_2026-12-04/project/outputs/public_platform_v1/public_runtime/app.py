"""Public read-only entrypoint; internal app.py and research workspace stay unchanged."""

from saferev.ui.public import render_public

if __name__ == "__main__":
    render_public()
