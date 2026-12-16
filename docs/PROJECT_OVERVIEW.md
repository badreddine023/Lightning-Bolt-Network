# Project overview

## What the repository currently provides

Lightning Bolt Network (LBN) is a local reference implementation for an application boundary that combines identity resolution, content-addressed credential data, and storage contribution records. The maintained implementation is `src/reference_node.py` and the corresponding tests are in `tests/test_reference_node.py`.

The implementation is deliberately small. `ReferenceNode` stores a DID registry, content bytes, and storage receipts in memory. The design makes the interfaces visible without requiring a chain node, IPFS daemon, network service, or Python dependency outside the standard library.

## Reference flow

```text
holder / verifier
       |
       v
[ in-memory DID resolver ] -----> DID document
       |
       +---- credential CID ----> [ in-memory content store ] ----> canonical JSON bytes
                                             |
                                             +---- [ storage receipt ] -> provider, size, demo proof
```

The executable sequence is:

1. `register_did` accepts only identifiers beginning with `did:phi:`.
2. `put_json` serializes a mapping with sorted keys and compact separators, then derives a demo CID from SHA-256 bytes.
3. `record_storage_receipt` records the provider, CID, payload size, and a deterministic hash over those fields.
4. `resolve_did` looks up the holder in the local registry.
5. `get_json` loads the stored JSON and recomputes its demo CID before returning it.
6. `verify_presentation` requires the credential subject ID to equal the resolved holder DID and requires a non-empty `proof.jws` field.

The command below runs this flow and emits machine-readable output:

```bash
python3 src/reference_node.py --json
```

The output is deterministic for the same input because the reference flow uses canonical JSON and fixed demo values.

## Trust boundaries

| Boundary | Current implementation | What it does not provide |
| --- | --- | --- |
| DID resolution | In-memory dictionary of `DidDocument` values | No Phi Chain read, network resolution, key rotation, or consistency guarantees |
| Content addressing | SHA-256 over canonical JSON with a `bafybeisimulated` prefix | No multicodec CID, IPFS block exchange, persistence, or peer retrieval |
| Credential checking | Subject binding and presence of `proof.jws` | No signature verification, issuer policy, expiry, status, or revocation checks |
| Storage receipt | Provider, CID, byte count, and deterministic hash | No proof-of-storage, independent verification, anti-replay protection, or settlement |
| DePIN rewards | Separate simulation in `depin_incentive_poc.py` | No ledger, smart contract, token issuance, economic security, or durable state |

These boundaries are important when reading the examples. A field named `publicKey`, a `jws` string, or a receipt `proof` is sample data or a test seam. It is not evidence that the repository performs the corresponding cryptographic operation.

## Relationship to Decentralized-Internet-Protocol

[Decentralized-Internet-Protocol](https://github.com/badreddine023/Decentralized-Internet-Protocol) is the broader protocol and design repository. Its architecture emphasizes a local-first storage primitive, provider-neutral adapters, local CID verification, and delaying governance until the resource loop is observable.

LBN complements that work in a narrower area:

- LBN demonstrates the SSI and DePIN-facing application boundary around a content reference and a storage record.
- The sibling repository defines the broader storage/protocol direction that a future LBN adapter could target.
- The repositories remain independently buildable and do not share runtime dependencies in this checkout.
- LBN does not copy the sibling repository's frontend, provider integrations, libp2p work, or smart contracts.

The current adapter seams are documented in [`REFERENCE_ARCHITECTURE.md`](REFERENCE_ARCHITECTURE.md).

## Commands and validation

The maintained reference flow and unit tests require Python 3.10 or newer and no third-party package:

```bash
python3 -m unittest discover -s tests -v
python3 src/reference_node.py
python3 src/reference_node.py --json
python3 src/ssi_resolver_poc.py
python3 src/depin_incentive_poc.py
```

The unit tests currently cover five cases:

- stable demo CID generation when JSON key order changes;
- content round-trip and receipt creation;
- a valid presentation;
- rejection of a credential bound to another subject;
- rejection of unknown DIDs and unavailable content.

`src/ipfs_cba_poc.py` is not part of the dependency-free flow. It imports `ipfshttpclient`, but the repository contains no dependency manifest. A clean checkout therefore raises `ModuleNotFoundError` before its simulated logic runs unless the package is installed separately. The script's use of Python `hash()` also makes its simulated CID process-dependent.

## Follow-on implementation work

A production-oriented implementation would need explicit interfaces and tests for a Phi Chain resolver, persistent content storage, standards-compliant CIDs, independently verifiable storage proofs, real signature verification, issuer trust, credential status and revocation, replay handling, and dependency/version management. The repository currently documents these as future adapter seams rather than implementing them.
