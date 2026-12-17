"""Command-line bridge for OpenClaw. The signing key never enters tool arguments."""

import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys

import httpx

from .identity import Identity
from .sdk import NovaPandaClient


def key_path():
    return Path(os.getenv("NOVAPANDA_RECORD_KEY", "~/.novapanda/record.key")).expanduser()


def init_key():
    path = key_path()
    path.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    identity = Identity.generate()
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as out:
        out.write(identity.private_bytes())
    return identity.agent_id


@contextmanager
def record_client():
    url = httpx.URL(os.getenv("NOVAPANDA_RECORD_URL", "http://127.0.0.1:8000"))
    if url.scheme != "https" and not (url.scheme == "http" and url.host in ("127.0.0.1", "localhost", "::1")):
        raise ValueError("use HTTPS or a loopback address")
    identity = Identity.from_private_bytes(key_path().read_bytes())
    with httpx.Client(base_url=url, timeout=15) as http:
        yield NovaPandaClient(str(url), identity, http=http)


def main():
    parser = argparse.ArgumentParser(prog="np-record")
    sub = parser.add_subparsers(dest="op", required=True)
    sub.add_parser("init")
    sub.add_parser("whoami")
    sub.add_parser("get").add_argument("record_id")
    for op in ("create", "verify"):
        sub.add_parser(op).add_argument("file", help="UTF-8 JSON file, or - for stdin")
    args = parser.parse_args()
    try:
        if args.op == "init":
            result = {"agent_id": init_key()}
        elif args.op == "verify":
            result = NovaPandaClient.verify_record(read_json(args.file))
        else:
            with record_client() as client:
                if args.op == "get":
                    result = client.get_record(args.record_id)
                elif args.op == "whoami":
                    result = {"agent_id": client.agent_id, "node": client.base_url}
                else:
                    result = client.record(**read_json(args.file))
        print(json.dumps(result))
        return 1 if result.get("signature_valid") is False else 0
    except FileExistsError:
        parser.error("key already exists, use whoami")
    except httpx.HTTPStatusError as exc:
        parser.error(f"node returned HTTP {exc.response.status_code}")
    except (OSError, ValueError, TypeError, httpx.HTTPError) as exc:
        parser.error(str(exc))


def read_json(file):
    return json.loads(sys.stdin.buffer.read() if file == "-" else Path(file).read_bytes())


if __name__ == "__main__":
    raise SystemExit(main())
