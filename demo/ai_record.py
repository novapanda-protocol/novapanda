"""Run a local HTTP digit recognition service, then record the actual request/result digest."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import socket
from threading import Thread
import time
from uuid import uuid4

from fastapi import FastAPI
import httpx
from collections import Counter
import gzip
from hashlib import sha256
from heapq import nsmallest
import uvicorn

from novapanda.hashing import result_hash_of_json
from novapanda.identity import Identity
from novapanda.node import create_app
from novapanda.record_cli import record_client
from novapanda.sdk import NovaPandaClient
from novapanda.store import SQLiteStore

OUT = Path(__file__).parent / "out" / "ai_record"


@contextmanager
def serve(app):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, log_level="error", ws="none"))
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(500):
                if server.started:
                    break
                if not thread.is_alive():
                    raise RuntimeError("local service failed to start")
                time.sleep(0.01)
            else:
                raise TimeoutError("local service startup timed out")
            yield f"http://127.0.0.1:{sock.getsockname()[1]}"
        finally:
            server.should_exit = True
            thread.join(timeout=5)


def digits():
    # UCI Optical Recognition of Handwritten Digits, scikit-learn's packaged subset.
    url = "https://raw.githubusercontent.com/scikit-learn/scikit-learn/1.6.1/sklearn/datasets/data/digits.csv.gz"
    cached = OUT / "digits.csv.gz"
    if cached.exists():
        raw = cached.read_bytes()
    else:
        response = httpx.get(url, timeout=30)
        response.raise_for_status()
        raw = response.content
    if sha256(raw).hexdigest() != "09f66e6debdee2cd2b5ae59e0d6abbb73fc2b0e0185d2e1957e9ebb51e23aa22":
        raise ValueError("unexpected digits dataset digest")
    if not cached.exists():
        cached.write_bytes(raw)
    return [list(map(int, line.split(b","))) for line in gzip.decompress(raw).splitlines()]


def run(client, index, image=None):
    rows = digits()
    training, test = rows[:-100], rows[-100 + index]
    provider = Identity.generate()
    service = FastAPI()

    @service.post("/predict")
    def predict(pixels: list[int]):
        def distance(row):
            return sum((a - b) ** 2 for a, b in zip(pixels, row[:-1], strict=True))

        nearest = nsmallest(5, training, key=distance)
        digit = Counter(row[-1] for row in nearest).most_common(1)[0][0]
        return {"digit": digit, "provider": provider.agent_id}

    pixels = test[:-1] if image is None else json.loads(image.read_bytes())
    if (not isinstance(pixels, list) or len(pixels) != 64
            or any(type(p) is not int or not 0 <= p <= 16 for p in pixels)):
        raise ValueError("expected 64 integer pixel intensities in [0,16]")
    with serve(service) as url:
        response = httpx.post(url + "/predict", json=pixels, trust_env=False)
        response.raise_for_status()
        result = response.json()

    evidence = {"input": pixels, "output": result}
    event = dict(external_trade_id="digits-" + uuid4().hex,
                 occurred_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 counterparty=result["provider"], provided="8x8 grayscale digit image",
                 received=f"5-NN prediction: {result['digit']}",
                 evidence_hash=result_hash_of_json(evidence))
    record = client.record(**event)
    fetched = client.get_record(record["record_id"])
    checks = client.verify_record(fetched)
    if not checks["signature_valid"] or fetched != record:
        raise RuntimeError("record mismatch")
    folder = OUT / event["external_trade_id"]
    folder.mkdir(parents=True)
    for name, data in (("evidence", evidence), ("event", event), ("record", record)):
        (folder / f"{name}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps({"prediction": result["digit"], "label": test[-1] if image is None else None,
                      "files": str(folder), **checks}, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=Path, help="JSON array of 64 grayscale pixels, range 0..16")
    parser.add_argument("--index", type=int, choices=range(100), default=0, metavar="0..99")
    parser.add_argument("--configured-node", action="store_true",
                        help="send event to NOVAPANDA_RECORD_URL using your np-record identity")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.configured_node:
        with record_client() as client:
            run(client, args.index, args.image)
    else:
        store = SQLiteStore(str(OUT / "records.sqlite"))
        with serve(create_app(store=store)) as url, httpx.Client(base_url=url, trust_env=False) as http:
            run(NovaPandaClient(url, Identity.generate(), http=http), args.index, args.image)


if __name__ == "__main__":
    main()
