import hashlib
import sys


def calculate_md5(text):
    return hashlib.md5(text.encode()).hexdigest()


if __name__ == "__main__":
    print(calculate_md5(sys.argv[1] if len(sys.argv) > 1 else input("Nhập chuỗi: ")))
