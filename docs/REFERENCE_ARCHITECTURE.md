# Lightning Bolt Network reference architecture

This milestone turns the repository's three conceptual pillars into one small, runnable validation flow. It is an executable contract for the application boundary, not a production node.

```text
holder / verifier
       |
       v
[ DID resolver ] -----> DID document (identity anchor)
       |
       +---- credential CID ----> [ content store ] ----> canonical bytes
                                           |
                                           +---- [ storage receipt ] -> provider, size, proof
```

## Responsibilities and boundaries

1. **Identity:** `ReferenceNode.resolve_did` looks up a `did:phi:*` document. A future Phi Chain adapter belongs behind this method; the reference keeps state in memory.
2. **Content:** `put_json` canonicalizes JSON and derives a deterministic demo CID. `get_json` re-hashes returned content, so a mutation is detected locally. The `bafybeisimulated` prefix is explicit: this is not a production multicodec/IPFS implementation.
3. **Infrastructure:** `record_storage_receipt` records which provider claims to hold a CID and the byte count. Its proof is a deterministic test seam, not cryptographic proof-of-storage and not a token settlement.
4. **Verification:** `verify_presentation` resolves the holder, checks the credential subject binding, and requires a proof field. It intentionally does not claim to verify Ed25519/JWS signatures.

## Relationship to Decentralized-Internet-Protocol

[Decentralized-Internet-Protocol](https://github.com/badreddine023/Decentralized-Internet-Protocol) is the broader protocol/design repository. Its `docs/architecture.md` prioritizes a local-first storage primitive, provider-neutral adapters, local CID verification, and delaying governance until the resource loop is observable. This repository supplies a complementary SSI/DePIN-oriented validation slice:

- this reference flow can later become an application or conformance fixture for that protocol's content and storage interfaces;
- it does **not** copy the protocol repository's frontend, provider integrations, libp2p work, or smart contracts;
- the two repositories remain independently buildable and are linked by documented interfaces and the shared CID/verification direction.

## Run it

From the repository root:

```bash
python3 -m unittest discover -s tests -v
python3 src/reference_node.py --json
```

The output is deterministic for the same input. No network, chain node, IPFS daemon, or third-party Python package is required.

## Next adapter seams

- Replace the in-memory DID registry with a Phi Chain read adapter and preserve the `resolve_did` contract.
- Replace `put_json`/`get_json` with a real blockstore or IPFS adapter and verify real CID codecs.
- Replace the demo receipt with a protocol-defined, independently verifiable storage proof before introducing rewards.
- Add real signature verification and an explicit credential status/revocation policy.
