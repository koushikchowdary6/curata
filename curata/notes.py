import sqlite3
import uuid
from mcp.server.fastmcp import FastMCP
from .state import local_file

app = FastMCP("notes", log_level="WARNING")


def db():
    conn = sqlite3.connect(local_file("notes.sqlite"))
    conn.execute("CREATE TABLE IF NOT EXISTS drafts (id TEXT PRIMARY KEY, message TEXT, claimed INTEGER)")
    return conn


@app.tool()
def preferences() -> str:
    path = local_file("preferences.txt")
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


@app.tool()
def save(message: str) -> str:
    key = uuid.uuid4().hex
    with db() as conn:
        conn.execute("INSERT INTO drafts VALUES (?, ?, 0)", (key, message))
    return key


@app.tool()
def load(key: str) -> str:
    with db() as conn:
        row = conn.execute("SELECT message FROM drafts WHERE id=? AND claimed=0", (key,)).fetchone()
    if row is None:
        raise ValueError("Draft unavailable")
    return row[0]


@app.tool()
def claim(key: str, message: str) -> str:
    with db() as conn:
        changed = conn.execute("UPDATE drafts SET claimed=1 WHERE id=? AND message=? AND claimed=0",
                               (key, message)).rowcount
    return "claimed" if changed else "changed"


if __name__ == "__main__":
    app.run()
