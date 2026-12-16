from pathlib import Path

from Crypto.Cipher import PKCS1_OAEP
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15


class RSACipher:
    def __init__(self, directory=None):
        self.directory = Path(directory) if directory else Path(__file__).with_name("keys")

    def generate_keys(self):
        self.directory.mkdir(parents=True, exist_ok=True)
        private_key = RSA.generate(2048)
        (self.directory / "privateKey.pem").write_bytes(private_key.export_key())
        (self.directory / "publicKey.pem").write_bytes(private_key.public_key().export_key())

    def key(self, filename):
        return RSA.import_key((self.directory / filename).read_bytes())

    def encrypt(self, message):
        data = message.encode("utf-8")
        if len(data) > 190:
            raise ValueError("RSA của bài này nhận tối đa 190 byte UTF-8.")
        cipher = PKCS1_OAEP.new(self.key("publicKey.pem"), hashAlgo=SHA256)
        return cipher.encrypt(data).hex()

    def decrypt(self, ciphertext):
        cipher = PKCS1_OAEP.new(self.key("privateKey.pem"), hashAlgo=SHA256)
        return cipher.decrypt(bytes.fromhex(ciphertext)).decode("utf-8")

    def sign(self, message):
        digest = SHA256.new(message.encode("utf-8"))
        return pkcs1_15.new(self.key("privateKey.pem")).sign(digest).hex()

    def verify(self, message, signature):
        verifier = pkcs1_15.new(self.key("publicKey.pem"))
        try:
            verifier.verify(SHA256.new(message.encode("utf-8")), bytes.fromhex(signature))
            return True
        except (ValueError, TypeError):
            return False
