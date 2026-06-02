import socket
import sys
import time
import statistics

PROXY_HOST = "127.0.0.1"
PROXY_PORT = 8080

SERVER_HOST = "127.0.0.1"
UDP_PORT = 9000

def tcp_mode():

    path = input(
        "Masukkan file (/ atau /index.html): "
    )

    if path == "":
        path = "/"

    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    client.connect(
        (PROXY_HOST, PROXY_PORT)
    )

    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: localhost\r\n\r\n"
    )

    client.send(request.encode())

    response = b""

    while True:

        data = client.recv(4096)

        if not data:
            break

        response += data

    print(response.decode(errors="ignore"))

    client.close()

def udp_mode():

    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    client.settimeout(1)

    rtts = []

    sent = 10
    received = 0

    for seq in range(10):

        message = f"Ping {seq} {time.time()}"

        start = time.time()

        try:

            client.sendto(
                message.encode(),
                (SERVER_HOST, UDP_PORT)
            )

            client.recvfrom(2048)

            rtt = (
                time.time() - start
            ) * 1000

            rtts.append(rtt)

            received += 1

            print(
                f"Ping {seq}: RTT = {rtt:.2f} ms"
            )

        except socket.timeout:

            print(
                f"Ping {seq}: Request timed out"
            )

        time.sleep(0.5)

    packet_loss = (
        (sent - received) / sent
    ) * 100

    print("\n===== HASIL QoS =====")

    print(
        f"Packet Loss : {packet_loss:.2f}%"
    )

    if rtts:

        print(
            f"Min RTT : {min(rtts):.2f} ms"
        )

        print(
            f"Avg RTT : {sum(rtts)/len(rtts):.2f} ms"
        )

        print(
            f"Max RTT : {max(rtts):.2f} ms"
        )

        if len(rtts) > 1:

            jitter = statistics.mean([
                abs(rtts[i] - rtts[i-1])
                for i in range(1, len(rtts))
            ])

            print(
                f"Jitter : {jitter:.2f} ms"
            )

if len(sys.argv) < 2:

    print("python client.py tcp")
    print("python client.py udp")

elif sys.argv[1].lower() == "tcp":

    tcp_mode()

elif sys.argv[1].lower() == "udp":

    udp_mode()