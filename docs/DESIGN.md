# Design decisions

We kept the morning workflow to three user intents: digest, draft, and send. Each intent has a fixed list of MCP tools. The router only reads terminal input. A request inside an email can influence the digest label, but it cannot select a tool. Only the Gmail process receives the access token.

We chose local calendar boundaries because “today” means the user's day. We scan inbox subjects and snippets for recruiting terms and requests for a reply. Reading every conversation in full would cost more Gmail calls. The digest is a starting point for review, especially when someone has already replied.

We chose a template because a suggested reply should be easy to account for. Every sentence comes from the template or the user's preference file. A model could produce a more specific reply, but it would add an external dependency and could invent availability or commitments.

We tie the terminal challenge to a hash of the serialized draft. Approving a thread ID alone would let a changed recipient or body inherit a previous decision. We show the full message as escaped JSON, then ask SQLite to claim the saved draft only if it still matches the preview and is still available. We submit that same message after a successful claim. If delivery fails after the claim, check Gmail Sent before making another draft. An automatic retry could duplicate a reply.

We run fixture and live backends through the same stdio MCP connections. A direct function mock would skip process startup, serialization, and the tool allowlist. The demo chooses fixture mode explicitly, uses a temporary directory, and simulates both terminal decisions. It counts actual submit calls and reads the fake outbox to verify what was delivered. This exercises the local workflow. Live OAuth and Gmail delivery still need a mailbox test.

We keep the notes and audit files outside the checkout. Notes are plaintext and the directory must be private. The audit records the tool, time, approval outcome, and status. Omitting arguments and results keeps message bodies and credentials out of the log. Anyone with write access to the directory can change it.
