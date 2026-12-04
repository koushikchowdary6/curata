import asyncio
from curata.cli import ask, connect


def test_digest_and_draft(tmp_path, monkeypatch):
    monkeypatch.setenv("CURATA_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("CURATA_MODE", "fixture")
    async def run():
        async with connect() as sessions:
            assert (await ask(sessions, "digest")).splitlines() == [
                "demo1 | needs response | 'Interview availability'",
                "demo2 | review | 'Application update'",
                "demo3 | review | 'Application decision'",
                "demo4 | needs response | 'Interview follow-up'",
            ]
            assert "recruiter@example.invalid" in await ask(sessions, "draft demo1")
    asyncio.run(run())
