from hashlib import sha256
from pathlib import Path

from ecdsa import BadSignatureError, NIST256p, SigningKey, VerifyingKey


class ECCCipher:
    def __init__(self, directory=None):
        self.directory = Path(directory) if directory else Path(__file__).with_name("keys")

    def generate_keys(self):
        self.directory.mkdir(parents=True, exist_ok=True)
        private_key = SigningKey.generate(curve=NIST256p)
        (self.directory / "privateKey.pem").write_bytes(private_key.to_pem())
        (self.directory / "publicKey.pem").write_bytes(private_key.verifying_key.to_pem())

    def sign(self, message):
        private_key = SigningKey.from_pem((self.directory / "privateKey.pem").read_bytes())
        return private_key.sign_deterministic(message.encode("utf-8"), hashfunc=sha256).hex()

    def verify(self, message, signature):
        public_key = VerifyingKey.from_pem((self.directory / "publicKey.pem").read_bytes())
        try:
            return public_key.verify(bytes.fromhex(signature), message.encode("utf-8"), hashfunc=sha256)
        except (ValueError, BadSignatureError):
            return False
