import socket
import threading
import os
import time

PROXY_PORT = 8080

WEB_SERVER_HOST = "127.0.0.1"
WEB_SERVER_PORT = 8000

CACHE_DIR = "cache"

os.makedirs(CACHE_DIR, exist_ok=True)

def handle_client(client_socket, addr):
    start_time = time.time()

    try:
        request = client_socket.recv(4096)

        first_line = request.decode(errors="ignore").split("\r\n")[0]
        path = first_line.split()[1]

        cache_file = os.path.join(
            CACHE_DIR,
            path.replace("/", "_").strip("_") or "index.html"
        )

        if os.path.exists(cache_file):

            with open(cache_file, "rb") as file:
                response = file.read()

            client_socket.sendall(response)

            print(f"[CACHE HIT] {path}")

        else:
            web_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            web_socket.connect(
                (WEB_SERVER_HOST, WEB_SERVER_PORT)
            )

            web_socket.sendall(request)

            response = b""

            while True:
                data = web_socket.recv(4096)

                if not data:
                    break

                response += data

            web_socket.close()

            with open(cache_file, "wb") as file:
                file.write(response)

            client_socket.sendall(response)

            print(f"[CACHE MISS] {path}")

        response_time = (time.time() - start_time) * 1000

        print(
            f"Client: {addr} | Time: {response_time:.2f} ms"
        )

    except Exception as e:

        error_response = (
            "HTTP/1.1 504 Gateway Timeout\r\n\r\n"
        ).encode()

        client_socket.sendall(error_response)

        print("Proxy Error:", e)

    finally:
        client_socket.close()

def start_proxy():
    proxy = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    proxy.bind(("0.0.0.0", PROXY_PORT))
    proxy.listen(5)

    print(f"Proxy running on port {PROXY_PORT}")

    while True:
        client_socket, addr = proxy.accept()

        threading.Thread(
            target=handle_client,
            args=(client_socket, addr),
            daemon=True
        ).start()

start_proxy()