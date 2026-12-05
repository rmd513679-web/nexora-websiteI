NEXORA — Native Proof-of-Work Blockchain

«Status: Experimental prototype / development planning. Not production-ready.

NEXORA is an educational and experimental blockchain project. It is not audited and must not be used to store or transfer real funds.»

Project Overview

NEXORA is a planned independent blockchain project with its own native coin, NXR.

- Project name: NEXORA
- Native coin: NXR
- Planned maximum supply: 30,000,000 NXR
- Consensus concept: Proof of Work (PoW)
- Development stage: Experimental prototype

The planned supply is a design target. It does not represent an independently audited or production-ready monetary system.

Current Features

- Proof-of-Work block mining demonstration
- SHA-256 block hashing
- Block and chain validation
- Reward and halving calculations
- Maximum supply validation
- Ed25519 digital signatures
- Transaction validation
- Transaction ID generation
- Transaction serialization and JSON support
- Sender nonce validation
- Duplicate transaction rejection
- Automated Python tests
- GitHub Actions CI workflow
- Bandit and dependency security scanning
- CodeQL analysis

Repository Structure

- "blockchain_core.py" — main NEXORA blockchain core
- "test_blockchain_core.py" — blockchain core tests
- "transaction.py" — transaction model and validation
- "test_transaction.py" — transaction tests
- "transaction_state.py" — transaction nonce and state management
- "test_transaction_state.py" — transaction state tests
- "digital_signature.py" — Ed25519 digital signature functions
- "test_digital_signature.py" — digital signature tests
- "prototype.py" — educational PoW demonstration
- "test_prototype (1).py" — prototype tests
- "requirements.txt" — Python dependencies
- ".github/workflows/main.yml" — automated testing and security workflow
- "whitepaper.md" — project whitepaper draft
- "tokenomics.md" — proposed tokenomics
- "roadmap.md" — development roadmap
- "protocol-notes.md" — protocol design notes
- "index.html" — project website

Tokenomics — Draft

- Planned maximum supply: 30,000,000 NXR
- Smallest unit: 100,000,000 units per NXR
- Initial block reward: 50 NXR
- Planned halving interval: 200,000 blocks

These parameters are experimental design choices and may change after further protocol review.

Run Tests

Requirements:

- Python 3.12
- Dependencies listed in "requirements.txt"

Install dependencies:

python -m pip install -r requirements.txt

Run the automated tests:

python -m unittest discover -s . -p "test*.py" -v

Run the educational prototype:

python prototype.py

Run the NEXORA blockchain core demonstration:

python blockchain_core.py

Security and Limitations

NEXORA is experimental software.

- No production wallet is provided.
- No peer-to-peer network is implemented.
- No public testnet is currently established.
- No independent security audit has been completed.
- The code is not suitable for real financial transactions.

Automated tests and security scans do not guarantee that the protocol is secure.

Development Roadmap

1. Complete and review the blockchain core.
2. Improve transaction and consensus validation.
3. Expand automated testing.
4. Finalize the protocol specification.
5. Develop a local multi-node test environment.
6. Review wallet and key-management design.
7. Obtain independent security review before considering any public launch.

---

NEXORA — Experimental Blockchain Development Project.
