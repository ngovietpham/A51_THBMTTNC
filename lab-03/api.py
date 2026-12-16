from flask import Flask, jsonify, request

from cipher.ecc import ECCCipher
from cipher.rsa import RSACipher

app = Flask(__name__)
rsa = RSACipher()
ecc = ECCCipher()


def field(name):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get(name), str):
        raise ValueError(f"Trường {name} phải là chuỗi.")
    return data[name]


@app.errorhandler(FileNotFoundError)
def missing_keys(_error):
    return jsonify(error="Hãy tạo cặp khóa trước."), 409


@app.errorhandler(ValueError)
def invalid_input(error):
    return jsonify(error=str(error)), 400


@app.get("/api/rsa/generate_keys")
def rsa_generate():
    rsa.generate_keys()
    return jsonify(message="Đã tạo cặp khóa RSA.")


@app.get("/api/ecc/generate_keys")
def ecc_generate():
    ecc.generate_keys()
    return jsonify(message="Đã tạo cặp khóa ECC.")


@app.post("/api/rsa/encrypt")
def encrypt():
    if field("key_type") != "public":
        raise ValueError("Mã hóa cần khóa công khai.")
    return jsonify(encrypted_message=rsa.encrypt(field("message")))


@app.post("/api/rsa/decrypt")
def decrypt():
    if field("key_type") != "private":
        raise ValueError("Giải mã cần khóa riêng.")
    return jsonify(decrypted_message=rsa.decrypt(field("ciphertext")))


@app.post("/api/rsa/sign")
def rsa_sign():
    return jsonify(signature=rsa.sign(field("message")))


@app.post("/api/ecc/sign")
def ecc_sign():
    return jsonify(signature=ecc.sign(field("message")))


@app.post("/api/rsa/verify")
def rsa_verify():
    return jsonify(is_verified=rsa.verify(field("message"), field("signature")))


@app.post("/api/ecc/verify")
def ecc_verify():
    return jsonify(is_verified=ecc.verify(field("message"), field("signature")))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=False)
