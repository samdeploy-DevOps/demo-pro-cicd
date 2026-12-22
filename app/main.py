import os
from datetime import datetime, timezone

from flask import Flask, jsonify

app = Flask(__name__)
STARTED_AT = datetime.now(timezone.utc).isoformat()


@app.get("/")
def index():
    return (
        "<h1>SamDeploy Demo 3 — CI/CD deployment live.</h1>"
        "<p>Python app deployed automatically by GitHub Actions on every push.</p>"
        f"<p>Container started: {STARTED_AT}</p>"
        "<p><small>Demo deployment by SamDeploy (Pro ₹9,999 proof). Not client work.</small></p>"
    )


@app.get("/health")
def health():
    return jsonify(status="ok", started_at=STARTED_AT)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
