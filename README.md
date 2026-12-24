<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/TLS-1.3-00C853?style=for-the-badge&logo=letsencrypt&logoColor=white" />
  <img src="https://img.shields.io/badge/Crypto-ECDHE%20%7C%20AES--GCM-FF6F00?style=for-the-badge&logo=gnuprivacyguard&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" />
</p>

<h1 align="center">🔐 TLS Key Exchange — ECDHE Demonstration</h1>

<p align="center">
  <b>A minimal, educational implementation of TLS 1.3-style key exchange using Elliptic-Curve Diffie–Hellman Ephemeral (ECDHE), HKDF session-key derivation, and AES-256-GCM authenticated encryption.</b>
</p>

---

## 📖 Overview

This project demonstrates the **cryptographic core** of a modern TLS handshake:

| Step | Operation | Standard |
|------|-----------|----------|
| 1 | **Key Generation** — each party creates an ephemeral EC key pair on NIST P-256 | FIPS 186-4 / SEC 2 |
| 2 | **ECDH Key Agreement** — both parties derive the same shared secret without ever transmitting it | RFC 7748 / SEC 1 |
| 3 | **Session Key Derivation** — the shared secret is stretched into a 256-bit symmetric key via HKDF-SHA256 | RFC 5869 |
| 4 | **Authenticated Encryption** — payloads are encrypted with AES-256-GCM providing confidentiality + integrity | NIST SP 800-38D |

A **live TLS socket demo** (`server.py` / `client.py`) ties it all together, enforcing `ECDHE+AESGCM` cipher suites over a real TLS channel.

---

## Run the loopback demo

From the repository root with Python 3.11+ installed, run the following commands.

```sh
python -m venv .venv
# Activate .venv in both terminals before continuing.
python -m pip install -r requirements.txt
python setup_lab.py
python server.py
```

In a second terminal run `python client.py`. The server accepts one TLS connection on 127.0.0.1:4443, replies with a greeting and exits. It is a raw socket, not an HTTP endpoint.

Generate the certificate once per checkout. The client trusts the local certificate and checks its IP address. The certificate expires after seven days. Never reuse an earlier published lab key.

```mermaid
sequenceDiagram
    participant C as client.py
    participant S as server.py
    C->>S: Connect to loopback port 4443
    S-->>C: Present locally generated certificate
    C->>C: Verify chain and IP address
    C->>S: Encrypted greeting
    S-->>C: Reply and close
```

The separate `tls_ecdhe.py` teaching example illustrates individual operations. Python's ssl library manages the socket handshake.

## 🔬 Cryptographic Pipeline

### 1. Elliptic-Curve Key Generation

Each party generates an **ephemeral** key pair on the **NIST P-256 (secp256r1)** curve:

```python
from cryptography.hazmat.primitives.asymmetric import ec

private_key = ec.generate_private_key(ec.SECP256R1())
public_key  = private_key.public_key()
```

> **Why ephemeral?** A fresh key pair per session guarantees **Perfect Forward Secrecy (PFS)** — compromise of a long-term key cannot decrypt past sessions.

### 2. ECDH Shared Secret Agreement

Both sides compute the **same shared secret** using each other's public key:

```python
shared_secret = private_key.exchange(ec.ECDH(), peer_public_key)
```

The shared secret never crosses the network.

### 3. HKDF Session Key Derivation

The raw shared secret is fed into **HKDF-SHA256** to produce a uniformly random 256-bit session key:

```python
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

session_key = HKDF(
    algorithm=hashes.SHA256(),
    length=32,
    salt=None,
    info=b"tls ecdhe key exchange",
).derive(shared_secret)
```

### 4. AES-256-GCM Authenticated Encryption

Application data is encrypted **and integrity-protected** in a single pass:

```python
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

aesgcm     = AESGCM(session_key)
nonce      = os.urandom(12)
ciphertext = aesgcm.encrypt(nonce, plaintext, None)
plaintext  = aesgcm.decrypt(nonce, ciphertext, None)
```

---

## 📚 References

- [RFC 8446 — TLS 1.3](https://datatracker.ietf.org/doc/html/rfc8446)
- [RFC 5869 — HKDF](https://datatracker.ietf.org/doc/html/rfc5869)
- [NIST SP 800-38D — AES-GCM](https://csrc.nist.gov/publications/detail/sp/800-38d/final)
- [NIST SP 800-56A — Key Agreement](https://csrc.nist.gov/publications/detail/sp/800-56a/rev-3/final)
- [Python `cryptography` library docs](https://cryptography.io/en/latest/)

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  <sub>Built with 🔑 by <a href="https://github.com/YeshwanthRajSelvaraj">Yeshwanth Raj Selvaraj</a></sub>
</p>

---

If you find this project useful, please consider giving it a ⭐ star!
