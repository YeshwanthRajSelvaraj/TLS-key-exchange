import socket
import ssl

HOST = '127.0.0.1'
PORT = 4443

def create_tls_client():
    context = ssl.create_default_context()

    # Self-signed cert (lab purpose)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    with socket.create_connection((HOST, PORT)) as sock:
        with context.wrap_socket(sock, server_hostname=HOST) as tls_client:
            print("🔐 Connected to TLS server")

            print("🔎 Cipher Used:", tls_client.cipher())
            print("🔎 TLS Version:", tls_client.version())

            tls_client.send(b"Hello TLS Server")
            response = tls_client.recv(1024)
            print("📨 Server says:", response.decode())

if __name__ == "__main__":
    create_tls_client()