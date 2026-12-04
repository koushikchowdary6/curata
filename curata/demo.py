import json
import os
from tempfile import TemporaryDirectory

from .cli import ask, connect
from .state import local_file


def send_count():
    records = local_file("audit.jsonl").read_text(encoding="utf-8").splitlines()
    return sum(record["tool"] == "gmail.submit" and record["status"] == "started"
               for record in map(json.loads, records))


async def demo():
    # This entry point owns its CLI process. Never inherit live mode or personal notes.
    with TemporaryDirectory(prefix="curata-demo-") as folder:
        os.environ.update(CURATA_MODE="fixture", CURATA_DATA_DIR=folder)
        async with connect() as sessions:
            print("Fixture inbox | simulated terminal decisions", flush=True)
            print(await ask(sessions, "digest"))
            draft = await ask(sessions, "draft demo1")
            header, body = draft.split("\n", 1)
            send = "send " + header.removeprefix("Draft ")
            expected = json.loads(body)

            def deny(preview, challenge):
                print("\nApproval preview\n" + preview, flush=True)
                return "no"

            def confirm(preview, challenge):
                if json.loads(preview) != expected:
                    raise RuntimeError("Preview changed")
                return challenge

            denied = await ask(sessions, send, deny)
            count = send_count()
            if denied != "Denied." or count != 0 or local_file("fixture-outbox.jsonl").exists():
                raise RuntimeError("Denial did not stop submission")
            print(f"Send calls after denial: {count}", flush=True)
            if await ask(sessions, send, confirm) != "submitted":
                raise RuntimeError("Fixture submission failed")
            count = send_count()
            outbox = local_file("fixture-outbox.jsonl").read_text(encoding="utf-8").splitlines()
            if count != 1 or list(map(json.loads, outbox)) != [expected]:
                raise RuntimeError("Fixture outbox differs from approved message")
            print(f"Send calls after confirmation: {count} (exact message verified)")
