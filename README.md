# Curata

Curata helps you find recruiting emails that need a reply and review exactly what will be sent before it leaves your inbox.

## Run the offline demo

From inside the clone, with Python 3.11 or newer:

```sh
python -m pip install -e ".[demo]"
curata demo
python -m pytest -q -s tests/test_approval.py::test_acceptance
```

Installation downloads dependencies. After installation, the demo runs offline. It starts both MCP servers, opens a temporary fixture inbox, and simulates denial and confirmation. The counts come from the tool audit. The demo also checks the message in the fake outbox against the preview.

**Fixture-backed output, excerpt**

```text
demo1 | interview invite | needs response | 'Interview availability'
demo2 | application update | review | 'Application update'
demo3 | rejection | review | 'Application decision'
demo4 | follow-up | needs response | 'Interview follow-up'

Approval preview
{
  "thread": "demo1",
  "recipient": "recruiter@example.invalid",
  "subject": "Interview availability",
  "parent": "<demo1@example.invalid>",
  "body": "Thanks for inviting me to interview. Could you send a few time slots and the time zone so I can confirm which works for me?"
}
Send calls after denial: 0
Send calls after confirmation: 1 (exact message verified)
```

## Limits

English keywords in subjects and snippets can miss a request or flag one you already handled. Drafts use a fixed template and an optional preference sentence. Live Gmail delivery is unverified. The OAuth Playground setup uses a short-lived access token.

## Try the controls yourself

In fixture mode, run `curata ask "digest"`, then `curata ask "draft demo1"`. Copy the draft ID into `curata ask "send DRAFT_ID"`. Check the preview and type the displayed challenge to confirm. Redirected input or output only produces a preview.

```mermaid
flowchart LR
    CLI -->|search or read thread| Gmail[Gmail MCP server]
    CLI -->|preferences and draft| Notes[Notes MCP server]
    CLI --> Approval{Approve exact draft?}
    Approval -->|yes| Claim[Claim unchanged draft in notes]
    Claim -->|claimed| Gmail
    Approval -->|no| Stop[Stop]
```

## Demo script

1. This is a fixture inbox with an invite, an update, a rejection, and a follow-up.
2. The invite asks for availability, and the follow-up asks for confirmation. Both need a response.
3. The interview template asks for times and a time zone. I can review the whole reply before it goes out.
4. The demo declines the first preview. The audit shows zero send calls.
5. Then it confirms the draft and checks the one message in the fixture outbox against that preview.

[Gmail setup](docs/GMAIL.md) · [Design decisions](docs/DESIGN.md)
