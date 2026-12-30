import hashlib
import sys


if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else input("Nhập chuỗi: ")
    print(hashlib.blake2b(text.encode()).hexdigest())
