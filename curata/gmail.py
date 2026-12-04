import base64
import json
import os
import re
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from email.utils import parseaddr
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from mcp.server.fastmcp import FastMCP
from .state import local_file

app = FastMCP("gmail", log_level="WARNING")
JOB = re.compile(r"interview|recruit|application|job opening", re.I)
ACTION = re.compile(r"availability|please (?:reply|confirm)|are you available", re.I)


def api(path, params=None, payload=None):
    url = "https://gmail.googleapis.com/gmail/v1/users/me/" + path
    if params:
        url += "?" + urlencode(params, doseq=True)
    req = Request(url, data=json.dumps(payload).encode() if payload else None,
                  headers={"Authorization": "Bearer " + os.environ["CURATA_GMAIL_TOKEN"],
                           "Content-Type": "application/json"})
    with urlopen(req, timeout=20) as response:
        return json.load(response)


def fixture():
    return os.environ.get("CURATA_MODE", "fixture") == "fixture"


def fixture_inbox():
    messages = [
        ("demo1", "recruiter", "Interview availability", "Please reply with your availability."),
        ("demo2", "applications", "Application update", "Your application is under review."),
        ("demo3", "hiring", "Application decision", "We have decided to move forward with another candidate."),
        ("demo4", "scheduling", "Interview follow-up", "Please confirm the time we discussed."),
    ]
    return [dict(thread=key, recipient=sender + "@example.invalid", subject=subject,
                 parent=f"<{key}@example.invalid>", snippet=snippet)
            for key, sender, subject, snippet in messages]


def message_type(row):
    subject = row["subject"].lower()
    text = subject + " " + row["snippet"].lower()
    if "another candidate" in text or "not moving forward" in text:
        return "rejection"
    if "follow-up" in subject:
        return "follow-up"
    if "interview" in subject and "availability" in text:
        return "interview invite"
    if "application update" in subject:
        return "application update"
    return "recruiting email"


def selected(msg):
    headers = {h["name"].lower(): h["value"] for h in msg["payload"]["headers"]}
    return dict(thread=msg["threadId"], recipient=parseaddr(headers.get("from", ""))[1],
                subject=headers.get("subject", ""), parent=headers.get("message-id", ""),
                snippet=msg.get("snippet", ""))


@app.tool()
def search() -> str:
    today = date.today()
    start, end = [int(datetime.combine(d, datetime.min.time()).timestamp())
                  for d in (today, today + timedelta(days=1))]
    if fixture():
        rows = fixture_inbox()
    else:
        params = dict(q=f"in:inbox after:{start-1} before:{end}", maxResults=100)
        rows = []
        while True:
            page = api("messages", params)
            for ref in page.get("messages", []):
                msg = api("messages/" + ref["id"], {"format": "metadata"})
                if start <= int(msg["internalDate"]) / 1000 < end:
                    rows.append(selected(msg))
            if not page.get("nextPageToken"):
                break
            params["pageToken"] = page["nextPageToken"]
    digest = [dict(thread=r["thread"], subject=r["subject"], kind=message_type(r),
                   status="needs response" if ACTION.search(r["subject"]+" "+r["snippet"]) else "review")
              for r in rows if JOB.search(r["subject"]+" "+r["snippet"])]
    return json.dumps(digest)


@app.tool()
def thread(key: str) -> str:
    if not re.fullmatch("[a-zA-Z0-9_-]+", key):
        raise ValueError("Invalid thread")
    if fixture():
        row = next((msg for msg in fixture_inbox() if msg["thread"] == key), None)
        if row is None:
            raise ValueError("Unknown fixture thread")
    else:
        msg = api("threads/" + key, {"format": "metadata"})["messages"][-1]
        if "SENT" in msg.get("labelIds", []):
            raise ValueError("You already replied")
        row = selected(msg)
    return json.dumps({**row, "kind": message_type(row)})


@app.tool()
def submit(message: str) -> str:
    data = json.loads(message)
    mail = EmailMessage()
    mail["To"] = data["recipient"]
    mail["Subject"] = data["subject"]
    mail["In-Reply-To"] = mail["References"] = data["parent"]
    mail.set_content(data["body"])
    if fixture():
        with local_file("fixture-outbox.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(data) + "\n")
    else:
        api("messages/send", payload=dict(threadId=data["thread"],
            raw=base64.urlsafe_b64encode(mail.as_bytes()).decode()))
    return "submitted"


if __name__ == "__main__":
    app.run()
