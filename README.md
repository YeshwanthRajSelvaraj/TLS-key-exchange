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

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         TLS KEY EXCHANGE                            │
│                        System Architecture                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│   ┌──────────────┐                        ┌──────────────┐          │
│   │    CLIENT     │                        │    SERVER     │          │
│   │  (client.py)  │                        │  (server.py)  │          │
│   └──────┬───────┘                        └──────┬───────┘          │
│          │                                       │                  │
│          │         TLS 1.3 Handshake             │                  │
│          │◄─────────────────────────────────────►│                  │
│          │                                       │                  │
│          │  1. ClientHello (supported ciphers)   │                  │
│          │──────────────────────────────────────►│                  │
│          │                                       │                  │
│          │  2. ServerHello + Certificate          │                  │
│          │◄──────────────────────────────────────│                  │
│          │                                       │                  │
│          │  3. ECDHE Key Exchange (SECP256R1)    │                  │
│          │◄─────────────────────────────────────►│                  │
│          │                                       │                  │
│          │  4. Derive Shared Secret (ECDH)       │                  │
│          │        ┌─────────────┐                │                  │
│          │        │ HKDF-SHA256 │                │                  │
│          │        │ Session Key │                │                  │
│          │        └─────────────┘                │                  │
│          │                                       │                  │
│          │  5. Encrypted Application Data        │                  │
│          │     (AES-256-GCM)                     │                  │
│          │◄─────────────────────────────────────►│                  │
│          │                                       │                  │
│   ┌──────┴───────┐                        ┌──────┴───────┐          │
│   │  TLS Context  │                        │  TLS Context  │          │
│   │  • Cipher:    │                        │  • cert.pem   │          │
│   │    ECDHE+     │                        │  • key.pem    │          │
│   │    AESGCM     │                        │  • Cipher:    │          │
│   │  • No cert    │                        │    ECDHE+     │          │
│   │    verify     │                        │    AESGCM     │          │
│   │    (lab mode) │                        │               │          │
│   └──────────────┘                        └──────────────┘          │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │              STANDALONE CRYPTO DEMO (tls_ecdhe.py)          │   │
│   ├─────────────────────────────────────────────────────────────┤   │
│   │                                                             │   │
│   │   Step 1        Step 2         Step 3          Step 4       │   │
│   │  ┌────────┐   ┌──────────┐   ┌───────────┐   ┌──────────┐  │   │
│   │  │ EC Key │──►│  ECDH    │──►│ HKDF      │──►│ AES-GCM  │  │   │
│   │  │ Gen    │   │ Exchange │   │ Key       │   │ Encrypt/ │  │   │
│   │  │P-256   │   │ Shared   │   │ Derivation│   │ Decrypt  │  │   │
│   │  │        │   │ Secret   │   │ SHA-256   │   │ 256-bit  │  │   │
│   │  └────────┘   └──────────┘   └───────────┘   └──────────┘  │   │
│   │                                                             │   │
│   └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📂 Project Structure

```
TLS-key-exchange/
├── tls_ecdhe.py        # Standalone ECDHE + AES-GCM cryptographic demo
├── server.py           # TLS 1.3 socket server (ECDHE+AESGCM enforced)
├── client.py           # TLS 1.3 socket client
├── cert.pem            # Self-signed X.509 certificate (lab use only)
├── key.pem             # EC private key for the certificate
├── requirements.txt    # Python dependencies
└── README.md           # You are here
```

---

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

## ⚡ Quick Start

### Prerequisites

- **Python 3.10+**
- **pip**

### Installation

```bash
# Clone the repository
git clone https://github.com/YeshwanthRajSelvaraj/TLS-key-exchange.git
cd TLS-key-exchange

# Create and activate a virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Standalone Crypto Demo

```bash
python tls_ecdhe.py
```

**Expected output:**

```
[+] EC keys generated
[+] Shared secret matched: True
[+] Session Key: <hex string>
[+] Encrypted: <hex ciphertext>
[+] Decrypted: Hello TLS Secure World
```

### Run the TLS Socket Demo

**Terminal 1 — Start the server:**

```bash
python server.py
```

**Terminal 2 — Connect the client:**

```bash
python client.py
```

**Expected output (client):**

```
🔐 Connected to TLS server
🔎 Cipher Used: ('TLS_AES_256_GCM_SHA384', 'TLSv1.3', 256)
🔎 TLS Version: TLSv1.3
📨 Server says: Hello from TLS Server
```

---

## 🛡️ Security Considerations

| Concern | Status | Notes |
|---------|--------|-------|
| Perfect Forward Secrecy | ✅ | Ephemeral ECDHE keys per session |
| Authenticated Encryption | ✅ | AES-256-GCM (AEAD) |
| Certificate Verification | ⚠️ Lab only | Self-signed cert; client skips hostname verification |
| Replay Protection | ✅ | Unique 96-bit random nonce per encryption |
| Key Derivation | ✅ | HKDF-SHA256 as specified by RFC 5869 |

> ⚠️ **Disclaimer:** This project is built for **educational and demonstration purposes**. The self-signed certificate and disabled hostname verification are intentional for local lab environments and must **never** be used in production.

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
