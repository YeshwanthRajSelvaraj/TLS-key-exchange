"""Create a short-lived certificate for the loopback demo. Run once locally."""
from datetime import datetime, timedelta, timezone
from ipaddress import ip_address
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

if Path('key.pem').exists() or Path('cert.pem').exists():
    raise SystemExit("Move the existing lab files aside before generating a new pair.")
key = ec.generate_private_key(ec.SECP256R1())
name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "localhost")])
now = datetime.now(timezone.utc)
cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
        .serial_number(x509.random_serial_number()).public_key(key.public_key())
        .not_valid_before(now - timedelta(minutes=1)).not_valid_after(now + timedelta(days=7))
        .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip_address("127.0.0.1"))]), False)
        .sign(key, hashes.SHA256()))
with Path('key.pem').open('xb') as out:
    Path('key.pem').chmod(0o600)
    out.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                serialization.NoEncryption()))
with Path('cert.pem').open('xb') as out:
    out.write(cert.public_bytes(serialization.Encoding.PEM))

