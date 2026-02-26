from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os

# -----------------------------
# STEP 1: Generate EC key pairs
# -----------------------------

client_private_key = ec.generate_private_key(ec.SECP256R1())
client_public_key = client_private_key.public_key()

server_private_key = ec.generate_private_key(ec.SECP256R1())
server_public_key = server_private_key.public_key()

print("[+] EC keys generated")

# -----------------------------
# STEP 2: Perform ECDH exchange
# -----------------------------

client_shared_secret = client_private_key.exchange(
    ec.ECDH(),
    server_public_key
)

server_shared_secret = server_private_key.exchange(
    ec.ECDH(),
    client_public_key
)

print("[+] Shared secret matched:",
      client_shared_secret == server_shared_secret)

# -----------------------------
# STEP 3: Derive TLS session key
# -----------------------------

session_key = HKDF(
    algorithm=hashes.SHA256(),
    length=32,           # 256-bit key
    salt=None,
    info=b"tls ecdhe key exchange",
).derive(client_shared_secret)

print("[+] Session Key:", session_key.hex())

# -----------------------------
# STEP 4: Encrypt data (AES-GCM)
# -----------------------------

aesgcm = AESGCM(session_key)
nonce = os.urandom(12)

message = b"Hello TLS Secure World"

ciphertext = aesgcm.encrypt(nonce, message, None)
plaintext = aesgcm.decrypt(nonce, ciphertext, None)

print("[+] Encrypted:", ciphertext.hex())
print("[+] Decrypted:", plaintext.decode())