import argparse
import socket
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from crypto_tools import new_rsa, public_pem, oaep, seal, unseal
from network import send_packet, recv_packet, shutdown


class ChatClient:
    def connect(self, host="127.0.0.1", port=12345):
        self.sock = socket.create_connection((host, port), timeout=10)
        try:
            self.server_public = load_pem_public_key(recv_packet(self.sock))
            key = new_rsa()
            send_packet(self.sock, public_pem(key))
            self.key = key.decrypt(recv_packet(self.sock), oaep())
            self.sock.settimeout(None)
            self.lock = threading.Lock()
            return self
        except Exception:
            shutdown(self.sock)
            raise

    def send(self, text):
        with self.lock:
            send_packet(self.sock, seal(self.key, text.encode()))

    def receive(self):
        return unseal(self.key, recv_packet(self.sock)).decode()

    def close(self):
        shutdown(self.sock)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=12345)
    args = parser.parse_args()
    client = ChatClient().connect(args.host, args.port)

    def receive():
        try:
            while True:
                print("\nNhận:", client.receive())
        except (EOFError, OSError):
            print("\nĐã ngắt kết nối")

    threading.Thread(target=receive, daemon=True).start()
    try:
        while True:
            text = input("Gửi (exit để thoát): ")
            client.send(text)
            if text == "exit":
                break
    except (EOFError, KeyboardInterrupt, OSError):
        pass
    finally:
        client.close()


if __name__ == "__main__":
    main()
