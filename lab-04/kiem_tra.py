import ast
import queue
from unittest.mock import patch
import asyncio
import base64
import hashlib
import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

from crypto_tools import new_rsa, oaep, public_pem, seal, unseal
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from hash.md5_hash import md5
from network import recv_packet, send_packet

ROOT = Path(__file__).resolve().parent
OFFLINE = "--offline" in sys.argv
if OFFLINE:
    sys.argv.remove("--offline")


class MemorySocket:
    def __init__(self):
        self.inbox = queue.Queue()
        self.buffer = bytearray()
        self.closed = False

    def settimeout(self, value):
        pass

    def recv(self, size):
        while not self.buffer:
            data = self.inbox.get(timeout=10)
            if data is None:
                return b""
            self.buffer.extend(data)
        count = min(size, 37, len(self.buffer))
        result = bytes(self.buffer[:count])
        del self.buffer[:count]
        return result

    def sendall(self, data):
        if self.closed or self.peer.closed:
            raise OSError("Closed")
        self.peer.inbox.put(data)

    def shutdown(self, how):
        self.close()

    def close(self):
        if not self.closed:
            self.closed = True
            self.inbox.put(None)
            self.peer.inbox.put(None)


def memory_pair():
    a, b = MemorySocket(), MemorySocket()
    a.peer, b.peer = b, a
    return a, b


class LocalChecks(unittest.TestCase):
    def test_syntax(self):
        for path in ROOT.rglob("*.py"):
            if not any(x in path.parts for x in (".venv", "deps", "__pycache__")):
                ast.parse(path.read_text(encoding="utf8"), filename=str(path))

    def test_md5(self):
        samples = [b"", b"a", b"abc", b"message digest", b"abcdefghijklmnopqrstuvwxyz",
                   b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
                   ("Tiếng Việt: Đặng Thị Ánh").encode(), bytes(range(256))]
        samples += [b"x" * n for n in [55, 56, 57, 63, 64, 65, 127, 128, 129, 4096]]
        for data in samples:
            with self.subTest(length=len(data)):
                self.assertEqual(md5(data), hashlib.md5(data).hexdigest())

    def test_aes_and_rsa(self):
        key = os.urandom(32)
        for data in [b"", "Xin chào".encode(), b"a" * 70000]:
            self.assertEqual(unseal(key, seal(key, data)), data)
        private = new_rsa()
        public = load_pem_public_key(public_pem(private))
        self.assertEqual(private.decrypt(public.encrypt(key, oaep()), oaep()), key)

    def test_chat_in_memory(self):
        from aes_rsa_socket.server import ChatServer
        from aes_rsa_socket.client import ChatClient
        server = ChatServer(log=lambda _: None)
        clients = []
        sockets = []
        try:
            for i in range(2):
                a, b = memory_pair()
                sockets.extend([a, b])
                with server.lock:
                    server.connections.add(b)
                threading.Thread(target=server.handle, args=(b, ("memory", i)), daemon=True).start()
                with patch("aes_rsa_socket.client.socket.create_connection", return_value=a):
                    clients.append(ChatClient().connect())
            deadline = time.monotonic() + 3
            while len(server.clients) < 2 and time.monotonic() < deadline:
                time.sleep(0.01)
            message = "Tiếng Việt và thông điệp dài " * 3000
            clients[0].send(message)
            self.assertEqual(clients[1].receive(), message)
            clients[1].send("Trả lời")
            self.assertEqual(clients[0].receive(), "Trả lời")
        finally:
            server.stopped.set()
            for sock in sockets:
                sock.close()

    def test_dh_local(self):
        from dh_key_pair.server import parameters, derive
        params = parameters()
        a, b = params.generate_private_key(), params.generate_private_key()
        self.assertEqual(derive(a, b.public_key()), derive(b, a.public_key()))

    def test_hash_cli(self):
        for name, expected in [
            ("md5_hash.py", hashlib.md5(b"abc").hexdigest()),
            ("md5_library.py", hashlib.md5(b"abc").hexdigest()),
            ("sha-256.py", hashlib.sha256(b"abc").hexdigest()),
            ("sha-3.py", hashlib.sha3_256(b"abc").hexdigest()),
            ("blake2.py", hashlib.blake2b(b"abc").hexdigest()),
        ]:
            result = subprocess.check_output([sys.executable, str(ROOT / "hash" / name), "abc"], text=True)
            self.assertEqual(result.strip(), expected)


@unittest.skipIf(OFFLINE, "Chế độ không mạng")
class NetworkChecks(unittest.TestCase):
    def test_packet_framing(self):
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        sender = socket.create_connection(listener.getsockname())
        receiver, _ = listener.accept()
        receiver.settimeout(5)
        try:
            data = "Việt".encode() * 1000
            raw = struct.pack("!I", len(data)) + data
            def transmit():
                for i in range(0, len(raw), 7):
                    sender.sendall(raw[i:i + 7])
                send_packet(sender, b"second")
            thread = threading.Thread(target=transmit)
            thread.start()
            self.assertEqual(recv_packet(receiver), data)
            self.assertEqual(recv_packet(receiver), b"second")
            thread.join()
        finally:
            sender.close()
            receiver.close()
            listener.close()

    def test_chat_two_clients(self):
        from aes_rsa_socket.server import ChatServer
        from aes_rsa_socket.client import ChatClient
        server = ChatServer(port=0, log=lambda _: None)
        port = server.start()
        clients = []
        try:
            a = ChatClient().connect(port=port)
            clients.append(a)
            b = ChatClient().connect(port=port)
            clients.append(b)
            b.sock.settimeout(5)
            a.sock.settimeout(5)
            limit = time.monotonic() + 3
            while len(server.clients) != 2 and time.monotonic() < limit:
                time.sleep(0.01)
            text = "Xin chào tiếng Việt! " * 4000
            a.send(text)
            self.assertEqual(b.receive(), text)
            b.send("Tin nhắn trả lời")
            self.assertEqual(a.receive(), "Tin nhắn trả lời")
            a.send("exit")
        finally:
            for client in clients:
                client.close()
            server.stop()

    def test_dh_equal_keys_and_message(self):
        from dh_key_pair.server import DHServer
        from dh_key_pair.client import exchange
        with tempfile.TemporaryDirectory() as temp:
            server = DHServer(port=0, log=lambda _: None, folder=temp)
            port = server.start()
            try:
                key, message, pem = exchange(port=port)
                self.assertEqual(bytes.fromhex(key), server.shared_keys[-1])
                self.assertEqual(message, server.message)
                self.assertEqual(pem, (Path(temp) / "server_public_key.pem").read_text())
            finally:
                server.stop()

    def test_websocket_two_clients(self):
        from websocket.server import WebService
        from tornado.websocket import websocket_connect
        server = WebService(port=0, log=lambda _: None)
        port = server.start()
        async def check():
            a = await websocket_connect(f"ws://127.0.0.1:{port}/websocket")
            b = await websocket_connect(f"ws://127.0.0.1:{port}/websocket")
            try:
                start = time.monotonic()
                first = await asyncio.wait_for(asyncio.gather(a.read_message(), b.read_message()), 5)
                second = await asyncio.wait_for(asyncio.gather(a.read_message(), b.read_message()), 5)
                self.assertEqual(first[0], first[1])
                self.assertIn(first[0], server.fruits)
                self.assertEqual(second[0], second[1])
                self.assertGreater(time.monotonic() - start, 4.5)
            finally:
                a.close()
                b.close()
        try:
            asyncio.run(check())
        finally:
            server.stop()


if __name__ == "__main__":
    unittest.main(verbosity=2)
