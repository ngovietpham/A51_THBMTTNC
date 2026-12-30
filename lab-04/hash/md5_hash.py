import math
import struct
import sys

SHIFTS = (7, 12, 17, 22) * 4 + (5, 9, 14, 20) * 4 + (4, 11, 16, 23) * 4 + (6, 10, 15, 21) * 4
CONSTANTS = tuple(int(abs(math.sin(i + 1)) * 2**32) for i in range(64))
MASK = 0xFFFFFFFF


def md5(data):
    if isinstance(data, str):
        data = data.encode()
    length = len(data) * 8
    data += b"\x80"
    data += b"\0" * ((56 - len(data) % 64) % 64)
    data += struct.pack("<Q", length % 2**64)
    state = [0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476]
    for offset in range(0, len(data), 64):
        words = struct.unpack("<16I", data[offset:offset + 64])
        a, b, c, d = state
        for i in range(64):
            if i < 16:
                f, g = (b & c) | (~b & d), i
            elif i < 32:
                f, g = (d & b) | (~d & c), (5 * i + 1) % 16
            elif i < 48:
                f, g = b ^ c ^ d, (3 * i + 5) % 16
            else:
                f, g = c ^ (b | ~d), (7 * i) % 16
            value = (a + f + CONSTANTS[i] + words[g]) & MASK
            shift = SHIFTS[i]
            rotated = ((value << shift) | (value >> (32 - shift))) & MASK
            a, b, c, d = d, (b + rotated) & MASK, b, c
        state = [(x + y) & MASK for x, y in zip(state, (a, b, c, d))]
    return struct.pack("<4I", *state).hex()


if __name__ == "__main__":
    print(md5(sys.argv[1] if len(sys.argv) > 1 else input("Nhập chuỗi: ")))
