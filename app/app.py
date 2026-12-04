import os, random, string, sqlite3
from urllib.parse import urlparse
from flask import Flask, request, jsonify, redirect, render_template, abort
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
# Trust the proxy (Vercel / nginx) so request.host_url has the right scheme + host
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Vercel's filesystem is read-only except /tmp; Docker uses the /data volume
DB = os.getenv("DB_PATH") or ("/tmp/links.db" if os.getenv("VERCEL") else "/data/links.db")
ALPHABET = string.ascii_letters + string.digits


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS links (
            code TEXT PRIMARY KEY, url TEXT NOT NULL,
            clicks INTEGER DEFAULT 0,
            created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")


def valid(url):
    p = urlparse(url)
    return p.scheme in ("http", "https") and bool(p.netloc)


@app.route("/")
def home():
    return render_template("index.html", env=os.getenv("APP_ENV", "dev"))


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/shorten", methods=["POST"])
def shorten():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    if not valid(url):
        return jsonify(error="Enter a valid http(s) URL"), 400
    code = (data.get("alias") or "").strip()
    with db() as c:
        if code:
            if not code.isalnum() or len(code) > 20:
                return jsonify(error="Alias must be letters/numbers (max 20)"), 400
            if c.execute("SELECT 1 FROM links WHERE code=?", (code,)).fetchone():
                return jsonify(error="Alias already taken"), 409
        else:
            while True:
                code = "".join(random.choices(ALPHABET, k=6))
                if not c.execute("SELECT 1 FROM links WHERE code=?", (code,)).fetchone():
                    break
        c.execute("INSERT INTO links (code, url) VALUES (?, ?)", (code, url))
    return jsonify(code=code, short=request.host_url + code, url=url), 201


@app.route("/api/links")
def links():
    with db() as c:
        rows = c.execute("SELECT * FROM links ORDER BY created DESC LIMIT 20").fetchall()
        total = c.execute("SELECT COUNT(*) n, COALESCE(SUM(clicks),0) s FROM links").fetchone()
    return jsonify(links=[dict(r) for r in rows], total_links=total["n"], total_clicks=total["s"])


@app.route("/api/links/<code>", methods=["DELETE"])
def delete(code):
    with db() as c:
        c.execute("DELETE FROM links WHERE code=?", (code,))
    return jsonify(deleted=code)


@app.route("/<code>")
def go(code):
    with db() as c:
        row = c.execute("SELECT url FROM links WHERE code=?", (code,)).fetchone()
        if not row:
            abort(404)
        c.execute("UPDATE links SET clicks = clicks + 1 WHERE code=?", (code,))
    return redirect(row["url"], 302)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)