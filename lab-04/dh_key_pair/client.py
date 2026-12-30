import argparse
import socket
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import dh
from dh_key_pair.server import derive
from crypto_tools import public_pem, unseal
from network import recv_packet, send_packet


def exchange(host="127.0.0.1", port=12346):
    with socket.create_connection((host, port), timeout=30) as sock:
        pem = recv_packet(sock)
        peer = serialization.load_pem_public_key(pem)
        if not isinstance(peer, dh.DHPublicKey):
            raise ValueError("Máy chủ không gửi khóa DH")
        private = peer.parameters().generate_private_key()
        key = derive(private, peer)
        send_packet(sock, public_pem(private))
        text = unseal(key, recv_packet(sock)).decode()
        return key.hex(), text, pem.decode()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=12346)
    args = p.parse_args()
    key, message, _ = exchange(port=args.port)
    print("Khóa chung:", key)
    print("Nhận:", message)
