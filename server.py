import socket
import ssl

HOST = '127.0.0.1'
PORT = 4443

def create_tls_server():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile="cert.pem", keyfile="key.pem")

    # Enforce strong TLS (ECDHE)
    context.set_ciphers("ECDHE+AESGCM")

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HOST, PORT))
    server_socket.listen(5)

    print(f"🔐 TLS Server running at https://{HOST}:{PORT}")

    with context.wrap_socket(server_socket, server_side=True) as tls_server:
        conn, addr = tls_server.accept()
        print("📥 Client connected:", addr)

        data = conn.recv(1024)
        print("📨 Received:", data.decode())

        conn.send(b"Hello from TLS Server")
        conn.close()

if __name__ == "__main__":
    create_tls_server()