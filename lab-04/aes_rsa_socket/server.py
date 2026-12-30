import argparse
import os
import socket
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from crypto_tools import new_rsa, public_pem, oaep, seal, unseal
from network import listener, recv_packet, send_packet, shutdown


class ChatServer:
    def __init__(self, host="127.0.0.1", port=12345, log=print):
        self.host, self.port, self.log = host, port, log
        self.key = new_rsa()
        self.clients = {}
        self.connections = set()
        self.lock = threading.Lock()
        self.stopped = threading.Event()

    def start(self):
        self.sock = listener(self.host, self.port)
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()
        self.log(f"Socket đang nghe tại {self.host}:{self.port}")
        return self.port

    def serve(self):
        while not self.stopped.is_set():
            try:
                conn, addr = self.sock.accept()
                conn.settimeout(10)
                with self.lock:
                    self.connections.add(conn)
                threading.Thread(target=self.handle, args=(conn, addr), daemon=True).start()
            except socket.timeout:
                continue
            except OSError:
                break

    def handle(self, conn, addr):
        try:
            send_packet(conn, public_pem(self.key))
            client_key = load_pem_public_key(recv_packet(conn))
            aes = os.urandom(32)
            send_packet(conn, client_key.encrypt(aes, oaep()))
            conn.settimeout(None)
            with self.lock:
                self.clients[conn] = (aes, threading.Lock())
            self.log(f"Client {addr} đã trao đổi khóa RSA/AES")
            while not self.stopped.is_set():
                text = unseal(aes, recv_packet(conn)).decode()
                if text == "exit":
                    break
                self.log(f"{addr}: {text}")
                with self.lock:
                    peers = list(self.clients.items())
                for peer, (key, lock) in peers:
                    if peer is not conn:
                        try:
                            with lock:
                                send_packet(peer, seal(key, text.encode()))
                        except OSError:
                            shutdown(peer)
        except (EOFError, OSError, ValueError) as exc:
            if not self.stopped.is_set():
                self.log(f"Ngắt kết nối {addr}: {exc}")
        except Exception as exc:
            self.log(f"Từ chối dữ liệu: {exc}")
        finally:
            with self.lock:
                self.clients.pop(conn, None)
                self.connections.discard(conn)
            shutdown(conn)

    def stop(self):
        self.stopped.set()
        shutdown(self.sock)
        with self.lock:
            peers = list(self.connections)
        for conn in peers:
            shutdown(conn)
        self.log("Đã dừng Socket server")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=12345)
    args = parser.parse_args()
    server = ChatServer(args.host, args.port)
    server.start()
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.stop()


if __name__ == "__main__":
    main()
