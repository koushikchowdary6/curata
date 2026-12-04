# Design decisions

The CLI recognizes three explicit intents. Each has an allowlist of MCP tools. Mail content never enters the router. The only servers in the packaged configuration are the Gmail adapter and local notes. They communicate over stdio and the client passes its Gmail credential only to the Gmail process.

Search uses local calendar boundaries, including changes in daylight saving time. The digest applies keyword rules to message metadata. This keeps the results explainable and can miss messages whose meaning depends on the full conversation.

The notes server exposes fixed operations for preferences and drafts inside a configured directory. The user controls that directory and both local processes. Keep the directory private. The terminal renders the full proposed envelope and body as escaped JSON so message-controlled terminal characters cannot change the preview.

Confirmation uses a digest of the serialized draft. SQLite conditionally claims the exact bytes shown to the user. Two concurrent attempts can only claim the same draft once. The sender uses those same bytes to build the Gmail reply. If submission fails after the claim, check Gmail Sent before preparing a new draft. Blind retries could deliver twice.

Audit entries record tool name, timestamp, approval and status. The audit file excludes arguments and results. This log serves local debugging. Anyone with write access to the directory could alter it.

The fixture backend uses the same MCP transport and tools as the live backend. Its outbox lets the acceptance test compare the submitted message with the approved preview. Live OAuth and delivery require a separately authorized mailbox.
