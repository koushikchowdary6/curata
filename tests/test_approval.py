import asyncio
import json
import sqlite3
import pytest
from curata.cli import ask, connect


def test_acceptance(tmp_path, monkeypatch):
    monkeypatch.setenv("CURATA_MODE", "fixture")
    monkeypatch.setenv("CURATA_DATA_DIR", str(tmp_path))
    folder = tmp_path / "fixture"

    async def run():
        async with connect() as sessions:
            print(await ask(sessions, "digest"))
            draft = await ask(sessions, "draft demo1")
            header, body = draft.split("\n", 1)
            key = header.split()[1]
            approved = json.loads(body)
            print(body)
            send = "send " + key
            assert await ask(sessions, send, lambda *_: None) == "Preview only."
            assert await ask(sessions, send, lambda *_: "no") == "Denied."
            def sends():
                entries = map(json.loads, (folder / "audit.jsonl").read_text().splitlines())
                return sum(e["tool"] == "gmail.submit" and e["status"] == "started" for e in entries)
            assert sends() == 0
            print("Send calls after denial:", sends())
            def confirm(preview, challenge):
                assert json.loads(preview) == approved
                return challenge
            assert await ask(sessions, send, confirm) == "submitted"
            with pytest.raises(RuntimeError):
                await ask(sessions, send, confirm)
            assert sends() == 1
            assert list(map(json.loads, (folder / "fixture-outbox.jsonl").read_text().splitlines())) == [approved]
            print("Send calls after confirmation:", sends(), "(exact message verified)")
            audit = (folder / "audit.jsonl").read_text()
            assert approved["recipient"] not in audit and approved["body"] not in audit
    asyncio.run(run())


@pytest.mark.parametrize("field", ["recipient", "subject", "thread", "body"])
def test_edit_invalidates(tmp_path, monkeypatch, field):
    monkeypatch.setenv("CURATA_MODE", "fixture")
    monkeypatch.setenv("CURATA_DATA_DIR", str(tmp_path))
    async def run():
        async with connect() as sessions:
            draft = await ask(sessions, "draft demo1")
            header, body = draft.split("\n", 1)
            key = header.split()[1]
            def edit(preview, challenge):
                changed = json.loads(body)
                changed[field] = "changed"
                with sqlite3.connect(tmp_path / "fixture" / "notes.sqlite") as db:
                    db.execute("UPDATE drafts SET message=? WHERE id=?", (json.dumps(changed), key))
                return challenge
            assert "changed" in await ask(sessions, "send " + key, edit)
            assert not (tmp_path / "fixture" / "fixture-outbox.jsonl").exists()
    asyncio.run(run())
