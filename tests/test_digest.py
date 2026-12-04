import asyncio
from curata.cli import ask, connect


def test_digest_and_draft(tmp_path, monkeypatch):
    monkeypatch.setenv("CURATA_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("CURATA_MODE", "fixture")
    async def run():
        async with connect() as sessions:
            assert (await ask(sessions, "digest")).splitlines() == [
                "demo1 | interview invite | needs response | 'Interview availability'",
                "demo2 | application update | review | 'Application update'",
                "demo3 | rejection | review | 'Application decision'",
                "demo4 | follow-up | needs response | 'Interview follow-up'",
            ]
            invite = await ask(sessions, "draft demo1")
            assert "recruiter@example.invalid" in invite
            assert "Could you send a few time slots and the time zone" in invite
            update = await ask(sessions, "draft demo2")
            assert "Could you share the next steps?" in update
    asyncio.run(run())
