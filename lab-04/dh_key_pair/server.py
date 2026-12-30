import argparse
import socket
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from crypto_tools import public_pem, seal
from network import listener, recv_packet, send_packet, shutdown


def derive(private_key, public_key):
    shared = private_key.exchange(public_key)
    return HKDF(algorithm=hashes.SHA256(), length=32, salt=None, info=b"lab04-dh").derive(shared)


def parameters():
    prime = int("".join("""FFFFFFFF FFFFFFFF C90FDAA2 2168C234 C4C6628B 80DC1CD1
29024E08 8A67CC74 020BBEA6 3B139B22 514A0879 8E3404DD
EF9519B3 CD3A431B 302B0A6D F25F1437 4FE1356D 6D51C245
E485B576 625E7EC6 F44C42E9 A637ED6B 0BFF5CB6 F406B7ED
EE386BFB 5A899FA5 AE9F2411 7C4B1FE6 49286651 ECE45B3D
C2007CB8 A163BF05 98DA4836 1C55D39A 69163FA8 FD24CF5F
83655D23 DCA3AD96 1C62F356 208552BB 9ED52907 7096966D
670C354E 4ABC9804 F1746C08 CA18217C 32905E46 2E36CE3B
E39E772C 180E8603 9B2783A2 EC07A28F B5C55DF0 6F4C52C9
DE2BCBF6 95581718 3995497C EA956AE5 15D22618 98FA0510
15728E5A 8AACAA68 FFFFFFFF FFFFFFFF""".split()), 16)
    return dh.DHParameterNumbers(prime, 2).parameters()


class DHServer:
    def __init__(self, host="127.0.0.1", port=12346, log=print, folder=None):
        self.host, self.port, self.log = host, port, log
        self.folder = Path(folder or Path(__file__).parent)
        self.message = "Thông điệp bí mật từ DH server"
        self.stopped = threading.Event()
        self.shared_keys = []
        self.connections = set()
        self.lock = threading.Lock()

    def start(self):
        self.log("Đang tạo khóa DH 2048-bit...")
        self.parameters = parameters()
        self.private = self.parameters.generate_private_key()
        self.pem = public_pem(self.private)
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "server_public_key.pem").write_bytes(self.pem)
        self.sock = listener(self.host, self.port)
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self.serve, daemon=True).start()
        self.log(f"DH server: {self.host}:{self.port}; đã lưu server_public_key.pem")
        return self.port

    def serve(self):
        while not self.stopped.is_set():
            try:
                conn, _ = self.sock.accept()
                conn.settimeout(10)
                with self.lock:
                    self.connections.add(conn)
                threading.Thread(target=self.handle, args=(conn,), daemon=True).start()
            except socket.timeout:
                continue
            except OSError:
                break

    def handle(self, conn):
        try:
            send_packet(conn, self.pem)
            peer = serialization.load_pem_public_key(recv_packet(conn))
            if not isinstance(peer, dh.DHPublicKey):
                raise ValueError("Cần khóa công khai DH")
            key = derive(self.private, peer)
            self.shared_keys.append(key)
            self.log(f"Khóa chung: {key.hex()}")
            send_packet(conn, seal(key, self.message.encode()))
        except Exception as exc:
            self.log(f"DH: {exc}")
        finally:
            with self.lock:
                self.connections.discard(conn)
            shutdown(conn)

    def stop(self):
        self.stopped.set()
        shutdown(self.sock)
        with self.lock:
            peers = list(self.connections)
        for peer in peers:
            shutdown(peer)
        self.log("Đã dừng DH server")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=12346)
    args = p.parse_args()
    server = DHServer(port=args.port)
    server.start()
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        server.stop()
