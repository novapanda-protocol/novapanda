from copy import deepcopy

from fastapi.testclient import TestClient
import httpx
import pytest

from novapanda.identity import Identity
from novapanda.node import create_app
from novapanda.sdk import NovaPandaClient
from novapanda.store import InMemoryStore, SQLiteStore


def event(peer):
    return dict(external_trade_id="camera-1", occurred_at="2026-12-18T10:00:00+08:00",
                counterparty=peer, provided="照片摘要", received="数字 7", evidence_hash="sha256:" + "a"*64)


def make_client(http, identity=None):
    return NovaPandaClient("http://testserver", identity or Identity.generate(), http=http)


@pytest.mark.parametrize("auth", [False, True])
def test_record_only(auth):
    store = InMemoryStore()
    http = TestClient(create_app(store=store, auth=auth))
    owner, peer, other = (make_client(http) for _ in range(3))
    fields = event(peer.agent_id)
    doc = owner.record(**fields)
    assert owner.record(**fields) == doc
    assert not store._d and not store._vdcs
    rid = doc["record_id"]
    assert peer.get_record(rid) == doc
    assert http.get("/records/" + rid).status_code == 401
    assert http.post("/records", json=doc).status_code == 401
    with pytest.raises(httpx.HTTPStatusError) as err:
        other.get_record(rid)
    assert err.value.response.status_code == 404
    with pytest.raises(httpx.HTTPStatusError) as err:
        other._post("/records", doc)
    assert err.value.response.status_code == 403
    with pytest.raises(httpx.HTTPStatusError) as err:
        owner.record(**dict(fields, received="changed"))
    assert err.value.response.status_code == 409
    assert owner.get_record(rid) == doc
    assert other.record(**fields)["record_id"] != rid
    assert owner.verify_record(doc)["signature_valid"]
    assert not owner.verify_record(doc)["counterparty_signed"]
    forged = deepcopy(doc)
    forged["claim"]["event"]["received"] = "changed"
    assert not http.post("/records/verify", json=forged).json()["signature_valid"]
    with pytest.raises(httpx.HTTPStatusError) as err:
        owner._post("/records", forged)
    assert err.value.response.status_code == 403
    assert not owner.verify_record(dict(doc, record_id="0"*64))["signature_valid"]
    for invalid in (dict(occurred_at="2026-12-18"), dict(evidence_hash="bad"),
                    dict(counterparty=owner.agent_id), dict(provided=" "), dict(state="SETTLED")):
        with pytest.raises(ValueError):
            owner.record(**dict(fields, **invalid))


def test_record_sqlite_reopen(tmp_path):
    db = str(tmp_path / "records.sqlite")
    owner = make_client(TestClient(create_app(store=SQLiteStore(db))))
    doc = owner.record(**event("camera-2"))
    reopened = make_client(TestClient(create_app(store=SQLiteStore(db))), owner.identity)
    assert reopened.get_record(doc["record_id"]) == doc
    assert reopened.record(**event("camera-2")) == doc
