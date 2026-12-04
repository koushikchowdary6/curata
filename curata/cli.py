import argparse
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
from datetime import datetime, timezone
import json
import os
import re
import sys
import tomllib
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from .state import local_file

ALLOW = {"digest": {"gmail.search"}, "draft": {"gmail.thread", "notes.preferences", "notes.save"}}


@asynccontextmanager
async def connect():
    config = tomllib.loads(Path(__file__).with_name("servers.toml").read_text())
    async with AsyncExitStack() as stack:
        sessions = {}
        for name, module in config["servers"].items():
            keys = ["CURATA_MODE", "CURATA_DATA_DIR", "USERPROFILE", "HOME", "SYSTEMROOT", "TEMP", "TMP"]
            if name == "gmail" and os.getenv("CURATA_MODE") == "gmail":
                keys.append("CURATA_GMAIL_TOKEN")
            params = StdioServerParameters(command=sys.executable, args=["-m", module],
                                           env={k: os.environ[k] for k in keys if k in os.environ})
            streams = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(*streams))
            await session.initialize()
            sessions[name] = session
        yield sessions


def audit(tool, approval, status):
    with local_file("audit.jsonl").open("a", encoding="utf-8") as stream:
        print(json.dumps(dict(time=datetime.now(timezone.utc).isoformat(), tool=tool,
                              approval=approval, status=status)), file=stream)


async def call(sessions, intent, tool, args=None, approval="unneeded"):
    if tool not in ALLOW[intent] or (tool == "gmail.submit" and approval != "confirmed"):
        raise PermissionError("Tool outside intent")
    server, name = tool.split(".")
    audit(tool, approval, "started")
    try:
        result = await sessions[server].call_tool(name, args or {})
        if result.isError:
            raise RuntimeError(f"{tool} failed")
        value = result.content[0].text if result.content else ""
    except Exception:
        audit(tool, approval, "failed")
        raise
    audit(tool, approval, "ok")
    return value


async def ask(sessions, prompt):
    if prompt.lower() in {"digest", "summarize today's job emails"}:
        rows = json.loads(await call(sessions, "digest", "gmail.search"))
        return "\n".join(f"{r['thread']} | {r['status']} | {ascii(r['subject'])}" for r in rows) or "No matches."
    match = re.fullmatch(r"draft ([\w-]+)", prompt)
    if match:
        row = json.loads(await call(sessions, "draft", "gmail.thread", {"key": match[1]}))
        pref = await call(sessions, "draft", "notes.preferences")
        if not row["parent"] or not row["recipient"]:
            raise ValueError("Missing reply headers")
        message = {k: row[k] for k in ("thread", "recipient", "subject", "parent")}
        message["body"] = "Thank you for reaching out. " + (pref or "Could you share the next steps?")
        key = await call(sessions, "draft", "notes.save", {"message": json.dumps(message)})
        return "Draft " + key + "\n" + json.dumps(message, indent=2)
    raise ValueError("Use digest or draft THREAD")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["ask"])
    parser.add_argument("prompt")
    args = parser.parse_args()
    async def run():
        async with connect() as sessions:
            print(await ask(sessions, args.prompt))
    asyncio.run(run())
