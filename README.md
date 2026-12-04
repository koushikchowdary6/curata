# Curata

Curata finds today's recruiting emails and prepares a reply you can review in the terminal.

## Try the fixture-backed demo

Use Python 3.11 or newer in an activated virtual environment. From the parent directory of your clone:

```sh
cd curata
python -m pip install -e ".[demo]"
python -m pytest -q -s tests/test_approval.py::test_acceptance
```

The demo starts both MCP servers, uses a temporary notes directory and simulates terminal decisions. An excerpt from its output:

```text
demo1 | needs response | 'Interview availability'
{
  "thread": "demo1",
  "recipient": "recruiter@example.invalid",
  "subject": "Interview availability",
  "parent": "<demo1@example.invalid>",
  "body": "Thank you for reaching out. Could you share the next steps?"
}
Send calls after denial: 0
Send calls after confirmation: 1 (exact message verified)
```

## Use the terminal yourself

Run `curata ask "digest"`, then `curata ask "draft demo1"`. Copy the generated draft ID into `curata ask "send DRAFT_ID"`. Review the JSON preview and type the displayed challenge to confirm. Any other answer cancels. With redirected input or output, the command previews only. Fixture mode writes confirmed replies to a local fake outbox.

```mermaid
flowchart LR
    User --> CLI[Terminal and intent router]
    CLI -->|MCP stdio| Gmail[Gmail server]
    CLI -->|MCP stdio| Notes[Local notes server]
    Gmail --> Backend[Fixture or Gmail API]
    Notes --> Local[Preferences and SQLite drafts]
    CLI --> Audit[Local audit log]
```

## Limits

The digest checks inbox messages from the machine's local day. English keywords in subjects and snippets flag recruiting messages and possible replies. A thread can appear twice. Review ambiguous messages yourself. Drafting reads the latest message's headers and snippet and uses a template. Write a sentence you are willing to send in `preferences.txt` to customize the body. There is no background sync.

See [Gmail setup](docs/GMAIL.md) for access and storage, and [design decisions](docs/DESIGN.md) for the approval boundary.
