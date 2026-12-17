"""A participant's signed account of an exchange. No ExchangeEngine transitions."""

from datetime import datetime
from unicodedata import normalize
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .canonical import canonical_bytes
from .hashing import sha256_hex
from .identity import Identity, verify

Label = Annotated[str, Field(min_length=1, max_length=256, pattern=r"^[^\x00-\x1f]+$")]


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    external_trade_id: Label
    occurred_at: Label
    counterparty: Label
    provided: Label
    received: Label
    evidence_hash: str = Field(pattern=r"^sha256:[0-9a-f]{64}$")

    @field_validator("*")
    @classmethod
    def clean(cls, value):
        if not value.strip() or value != value.strip():
            raise ValueError("empty or padded field")
        return normalize("NFC", value)

    @field_validator("occurred_at")
    @classmethod
    def require_offset(cls, value):
        if datetime.fromisoformat(value).tzinfo is None:
            raise ValueError("timestamp must include timezone")
        return value


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal["novapanda.record/v1"]
    reporter: str = Field(pattern=r"^ed25519:[1-9A-HJ-NP-Za-km-z]{32,44}$")
    event: Event

    @model_validator(mode="after")
    def different_parties(self):
        if self.reporter == self.event.counterparty:
            raise ValueError("counterparty must differ from reporter")
        return self

    def record_id(self):
        return sha256_hex(canonical_bytes([self.version, self.reporter, self.event.external_trade_id]))


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    record_id: str = Field(pattern=r"^[0-9a-f]{64}$")
    claim: Claim
    signature: str = Field(pattern=r"^[A-Za-z0-9_-]{86}$")

    def valid(self):
        return self.record_id == self.claim.record_id() and verify(
            self.claim.reporter, self.signature, canonical_bytes(self.claim.model_dump())
        )


def sign_record(identity: Identity, event: Event) -> Record:
    claim = Claim(version="novapanda.record/v1", reporter=identity.agent_id, event=event)
    return Record(record_id=claim.record_id(), claim=claim,
                  signature=identity.sign(canonical_bytes(claim.model_dump())))


def check_record(record: Record):
    return {"record_id": record.record_id, "signature_valid": record.valid(),
            "scope": "reporter_only", "counterparty_signed": False}


def mount_records(app, store, authenticate):
    from fastapi import Depends, HTTPException

    @app.post("/records", response_model=Record, tags=["Record Only"])
    def append_record(record: Record, caller: str = Depends(authenticate)):
        if caller != record.claim.reporter or not record.valid():
            raise HTTPException(403, "invalid reporter or signature")
        doc = record.model_dump()
        saved = store.record_insert(doc)
        if saved != doc:
            raise HTTPException(409, "external_trade_id already used for different data")
        return saved

    @app.post("/records/verify", tags=["Record Only"])
    def verify_record(record: Record):
        return check_record(record)

    @app.get("/records/{record_id}", response_model=Record, tags=["Record Only"])
    def read_record(record_id: str, caller: str = Depends(authenticate)):
        doc = store.record_get(record_id)
        if not doc or caller not in (doc["claim"]["reporter"], doc["claim"]["event"]["counterparty"]):
            raise HTTPException(404, "record not found")
        return doc
