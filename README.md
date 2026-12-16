# Lightning Bolt Network

Lightning Bolt Network (LBN) is a research and proof-of-concept repository for connecting three application concerns:

- **Self-sovereign identity (SSI):** resolve a `did:phi:*` identifier and check that a credential subject matches the resolved holder.
- **Content-addressed data:** canonicalize JSON, derive a deterministic demo CID, and verify the stored bytes locally.
- **DePIN-oriented storage accounting:** record a provider, content identifier, byte count, and deterministic demo receipt.

The current implementation is a dependency-free local reference flow. It is not a blockchain node, an IPFS node, a wallet, or a production credential verifier.

## Status

The repository contains runnable Python proof-of-concepts and five unit tests for the reference node. The primary maintained example is `src/reference_node.py`, which joins DID resolution, content storage, local CID verification, and a storage receipt in one in-memory flow. The other scripts are earlier demonstrations with different limitations; see [the detailed project overview](docs/PROJECT_OVERVIEW.md).

## Runnable reference flow

From the repository root, run:

```bash
python3 -m unittest discover -s tests -v
python3 src/reference_node.py --json
```

The reference command prints a deterministic JSON object containing the holder DID, simulated CID, verification result, provider, byte count, and receipt proof. It uses only the Python standard library and makes no network calls.

The flow is:

1. Register an in-memory `did:phi:holder-001` document.
2. Canonicalize a credential and store its bytes under a demo CID.
3. Record a storage receipt for `provider-001`.
4. Resolve the holder, retrieve the credential, re-hash it, and check the subject binding plus presence of a `proof.jws` field.

## Setup and usage

Requirements:

- Python 3.10 or newer. The source uses modern type syntax such as `dict[str, ...]` and `X | None`.
- No package installation is needed for the maintained reference flow or its tests.

Clone and enter the repository:

```bash
git clone https://github.com/badreddine023/Lightning-Bolt-Network.git
cd Lightning-Bolt-Network
```

Run the maintained example in human-readable form or as JSON:

```bash
python3 src/reference_node.py
python3 src/reference_node.py --json
```

Run the self-contained SSI/CBA demonstration:

```bash
python3 src/ssi_resolver_poc.py
```

Run the DePIN incentive simulation:

```bash
python3 src/depin_incentive_poc.py
```

`src/ipfs_cba_poc.py` is a legacy IPFS-shaped demonstration. It imports `ipfshttpclient` even though the current code path is simulated, and the repository does not provide a requirements file. In a clean checkout it therefore fails before execution unless that package is installed separately. Its CID also uses Python's process-randomized `hash()` and is not suitable for reproducible content addressing.

## Repository structure

```text
src/reference_node.py       Maintained local reference flow
src/ssi_resolver_poc.py     SSI and simulated content-addressing PoC
src/depin_incentive_poc.py  DePIN provider/reward simulation
src/ipfs_cba_poc.py         Legacy IPFS-shaped PoC
tests/test_reference_node.py Unit tests for the reference node
docs/REFERENCE_ARCHITECTURE.md
                            Component responsibilities and adapter seams
docs/CORE_PROTOCOL.md       High-level conceptual protocol description
docs/PROJECT_OVERVIEW.md    Detailed flow, boundaries, and repository relationship
docs/CODING_STANDARDS.md    Python contribution conventions
```

## Relationship to Decentralized-Internet-Protocol

[Decentralized-Internet-Protocol](https://github.com/badreddine023/Decentralized-Internet-Protocol) is the broader protocol and design repository. LBN provides a small SSI/DePIN-oriented validation slice that can later serve as an application or conformance fixture for content and storage interfaces. The repositories are independently buildable. LBN does not include that repository's frontend, provider integrations, libp2p work, or smart contracts.

## Trust boundaries and limitations

The reference node keeps all state in process memory. Its DID registry is not backed by Phi Chain, its CID is a SHA-256-derived demo string rather than a standards-compliant multicodec CID, and its storage receipt is not cryptographic proof-of-storage. Credential verification checks the holder binding and that a `jws` value exists; it does not verify an Ed25519/JWS signature, issuer trust, expiration, status, or revocation.

The DePIN script uses mutable module-global state, random acceptance of proof submissions, and a simulated PHI balance. It does not connect to a ledger or issue tokens. The SSI and IPFS examples also use in-memory simulations and should not be read as network interoperability tests.

## Testing and validation

The maintained test suite covers deterministic CID generation across JSON key order, content round trips, storage receipts, valid presentations, wrong-subject rejection, and missing DID/content errors:

```bash
python3 -m unittest discover -s tests -v
```

The SSI script contains assertion-based success and rejection cases and can be run directly. The reference architecture documents the expected output and adapter boundaries.

## Roadmap

The next implementation seams are documented in [`docs/REFERENCE_ARCHITECTURE.md`](docs/REFERENCE_ARCHITECTURE.md):

- add a real Phi Chain DID read adapter behind `resolve_did`;
- replace the in-memory store with a blockstore or IPFS adapter using real CID codecs;
- define independently verifiable storage proofs before introducing rewards;
- add real signature verification and explicit credential status/revocation rules;
- add dependency metadata and tests for any supported external integrations.

## License

See [LICENSE](LICENSE).
