"""Dependency-free reference flow for the Lightning Bolt Network.

This module validates the architecture described in ``docs/REFERENCE_ARCHITECTURE.md``:
DID resolution, content-addressed storage, and an auditable storage contribution.
It is deliberately a local simulation. It does not implement real Ed25519 signatures,
IPFS networking, a blockchain, or token settlement.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Mapping

JsonObject = dict[str, Any]


def canonical_json(value: Mapping[str, Any]) -> bytes:
    """Return stable UTF-8 bytes for content hashing."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def cid_for(content: Mapping[str, Any]) -> str:
    """Create a deterministic demo CID from canonical JSON bytes.

    The ``bafybeisimulated`` prefix is intentional: this is not a multicodec CID
    implementation and must not be confused with a production IPFS CID.
    """
    digest = hashlib.sha256(canonical_json(content)).hexdigest()
    return f"bafybeisimulated{digest[:32]}"


@dataclass(frozen=True)
class DidDocument:
    did: str
    verification_method: str
    service_endpoint: str


@dataclass(frozen=True)
class StorageReceipt:
    provider: str
    cid: str
    size_bytes: int
    proof: str


@dataclass
class ReferenceNode:
    """Small local model of the LBN application boundary."""

    did_registry: dict[str, DidDocument] = field(default_factory=dict)
    content_store: dict[str, bytes] = field(default_factory=dict)
    receipts: list[StorageReceipt] = field(default_factory=list)

    def register_did(self, document: DidDocument) -> None:
        if not document.did.startswith("did:phi:"):
            raise ValueError("reference registry only accepts did:phi identifiers")
        self.did_registry[document.did] = document

    def resolve_did(self, did: str) -> DidDocument:
        try:
            return self.did_registry[did]
        except KeyError as exc:
            raise LookupError(f"DID is not registered: {did}") from exc

    def put_json(self, content: Mapping[str, Any]) -> str:
        payload = canonical_json(content)
        cid = cid_for(content)
        self.content_store[cid] = payload
        return cid

    def get_json(self, cid: str) -> JsonObject:
        try:
            payload = self.content_store[cid]
        except KeyError as exc:
            raise LookupError(f"content is not available: {cid}") from exc
        value = json.loads(payload)
        if not isinstance(value, dict) or cid_for(value) != cid:
            raise ValueError("stored content failed local CID verification")
        return value

    def record_storage_receipt(self, provider: str, cid: str) -> StorageReceipt:
        payload = self.content_store.get(cid)
        if payload is None:
            raise LookupError(f"cannot receipt unavailable content: {cid}")
        proof = hashlib.sha256(f"{provider}:{cid}:{len(payload)}".encode()).hexdigest()
        receipt = StorageReceipt(provider, cid, len(payload), proof)
        self.receipts.append(receipt)
        return receipt

    def verify_presentation(self, holder_did: str, credential_cid: str) -> bool:
        """Verify the demo's binding and proof presence, not a real signature."""
        self.resolve_did(holder_did)
        credential = self.get_json(credential_cid)
        subject = credential.get("credentialSubject", {})
        proof = credential.get("proof", {})
        return subject.get("id") == holder_did and bool(proof.get("jws"))


def demo() -> dict[str, Any]:
    node = ReferenceNode()
    holder = DidDocument(
        did="did:phi:holder-001",
        verification_method="did:phi:holder-001#keys-1",
        service_endpoint="https://example.invalid/holder",
    )
    node.register_did(holder)
    credential = {
        "type": ["VerifiableCredential", "NetworkAccessCredential"],
        "issuer": "did:phi:issuer-001",
        "credentialSubject": {"id": holder.did, "tier": "community"},
        "proof": {"jws": "simulated-proof"},
    }
    cid = node.put_json(credential)
    receipt = node.record_storage_receipt("provider-001", cid)
    verified = node.verify_presentation(holder.did, cid)
    return {"holder": holder.did, "cid": cid, "verified": verified, "receipt": receipt}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable output")
    args = parser.parse_args()
    result = demo()
    output = {
        "holder": result["holder"],
        "cid": result["cid"],
        "verified": result["verified"],
        "receipt": result["receipt"].__dict__,
    }
    print(json.dumps(output, sort_keys=True) if args.json else f"verified={output['verified']} cid={output['cid']} size={output['receipt']['size_bytes']}B")


if __name__ == "__main__":
    main()
