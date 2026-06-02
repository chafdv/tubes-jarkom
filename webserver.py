import socket
import threading
import os

TCP_PORT = 8000
UDP_PORT = 9000

def handle_http(conn, addr):
    try:
        request = conn.recv(4096).decode(errors="ignore")

        if not request:
            return

        first_line = request.split("\r\n")[0]
        parts = first_line.split()

        if len(parts) < 2:
            return

        method = parts[0]
        path = parts[1]

        if method != "GET":
            conn.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
            return

        if path == "/":
            path = "/index.html"

        filename = path.lstrip("/")

        if not os.path.exists(filename):
            body = b"<h1>404 Not Found</h1>"

            response = (
                f"HTTP/1.1 404 Not Found\r\n"
                f"Content-Length: {len(body)}\r\n\r\n"
            ).encode() + body

            conn.sendall(response)
            return

        with open(filename, "rb") as file:
            body = file.read()

        response = (
            f"HTTP/1.1 200 OK\r\n"
            f"Content-Length: {len(body)}\r\n\r\n"
        ).encode() + body

        conn.sendall(response)

        print(f"[HTTP] {addr} -> {filename}")

    except Exception as e:
        print("Error:", e)

    finally:
        conn.close()

def tcp_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(("0.0.0.0", TCP_PORT))
    server.listen(5)

    print(f"HTTP Server running on port {TCP_PORT}")

    while True:
        conn, addr = server.accept()

        threading.Thread(
            target=handle_http,
            args=(conn, addr),
            daemon=True
        ).start()

def udp_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind(("0.0.0.0", UDP_PORT))

    print(f"UDP Echo Server running on port {UDP_PORT}")

    while True:
        data, addr = server.recvfrom(2048)
        server.sendto(data, addr)

threading.Thread(target=udp_server, daemon=True).start()
tcp_server()