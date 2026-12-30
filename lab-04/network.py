import json
import socket
import struct


def read_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise EOFError("Kết nối đã đóng")
        data.extend(chunk)
    return bytes(data)


def send_packet(sock, data):
    if not isinstance(data, bytes):
        data = json.dumps(data, ensure_ascii=False).encode()
    if len(data) > 2_000_000:
        raise ValueError("Thông điệp quá lớn")
    sock.sendall(struct.pack("!I", len(data)) + data)


def recv_packet(sock):
    size = struct.unpack("!I", read_exact(sock, 4))[0]
    if size > 2_000_000:
        raise ValueError("Thông điệp quá lớn")
    return read_exact(sock, size)


def recv_json(sock):
    return json.loads(recv_packet(sock))


def listener(host, port):
    sock = socket.socket()
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((host, port))
    sock.listen()
    sock.settimeout(0.3)
    return sock


def shutdown(sock):
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    sock.close()
