import json
import os
import runpy
import sys
from functools import partial
from pathlib import Path
from threading import Thread
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from PyQt5 import QtWidgets
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parent


def start_local_api(algorithm):
    if algorithm == "caesar":
        candidates = [
            ROOT.parent / "lab-02" / "lab-02",
            ROOT.parent / "lab-02",
            Path("E:/A51_THBMTTNC-git/lab-02/lab-02"),
        ]
        if "LAB02_DIR" in os.environ:
            candidates.insert(0, Path(os.environ["LAB02_DIR"]))
        previous_lab = next((p for p in candidates if (p / "api.py").is_file()), None)
        if previous_lab is None:
            raise ValueError("Đặt LAB02_DIR trỏ tới thư mục chứa api.py của lab-02.")
        sys.path.insert(0, str(previous_lab))
        app = runpy.run_path(str(previous_lab / "api.py"))["app"]
    else:
        from api import app
    server = make_server("127.0.0.1", 0, app)
    Thread(target=server.serve_forever, daemon=True).start()
    return server


class CipherWindow(QtWidgets.QMainWindow):
    def __init__(self, form, algorithm, base_url):
        super().__init__()
        self.ui = form()
        self.ui.setupUi(self)
        self.algorithm = algorithm
        self.base_url = f"{base_url}/api/{algorithm}"
        self.http = build_opener(ProxyHandler({}))
        for button in self.findChildren(QtWidgets.QPushButton):
            action = button.objectName().removeprefix("btn_")
            button.clicked.connect(partial(self.execute, action))

    def call(self, action, payload=None):
        body = None if payload is None else json.dumps(payload).encode()
        request = Request(f"{self.base_url}/{action}", data=body,
                          headers={"Content-Type": "application/json"})
        with self.http.open(request, timeout=10) as response:
            return json.load(response)

    def execute(self, action, checked=False):
        try:
            message = self.perform(action)
        except HTTPError as error:
            try:
                message = json.load(error)["error"]
            except (ValueError, KeyError):
                message = f"API trả về HTTP {error.code}."
        except OSError:
            message = "Không kết nối được API. Kiểm tra máy chủ đang chạy."
        except ValueError as error:
            message = str(error)
        self.statusBar().showMessage(message)

    def perform(self, action):
        ui = self.ui
        if action == "generate_keys":
            return self.call(action)["message"]
        if action == "sign":
            result = self.call(action, {"message": ui.txt_info.toPlainText()})
            ui.txt_signature.setPlainText(result["signature"])
            return "Đã ký thông điệp."
        if action == "verify":
            result = self.call(action, {"message": ui.txt_info.toPlainText(),
                                        "signature": ui.txt_signature.toPlainText()})
            return "Chữ ký hợp lệ." if result["is_verified"] else "Chữ ký không hợp lệ."
        if action == "encrypt":
            plain_text = ui.txt_plain_text.toPlainText()
            if self.algorithm == "caesar":
                result = self.call("encrypt", {"plain_text": plain_text, "key": ui.txt_key.value()})
                ciphertext = result["cipher_text"]
            else:
                result = self.call("encrypt", {"message": plain_text, "key_type": "public"})
                ciphertext = result["encrypted_message"]
            ui.txt_cipher_text.setPlainText(ciphertext)
            return "Đã mã hóa."
        ciphertext = ui.txt_cipher_text.toPlainText()
        if self.algorithm == "caesar":
            result = self.call("decrypt", {"cipher_text": ciphertext, "key": ui.txt_key.value()})
            plain_text = result["plain_text"]
        else:
            result = self.call("decrypt", {"ciphertext": ciphertext, "key_type": "private"})
            plain_text = result["decrypted_message"]
        ui.txt_plain_text.setPlainText(plain_text)
        return "Đã giải mã."


def run(form, algorithm):
    app = QtWidgets.QApplication(sys.argv)
    server = None
    base_url = "http://127.0.0.1:5000"
    if "--local" in sys.argv:
        try:
            server = start_local_api(algorithm)
        except (ValueError, OSError, ImportError) as error:
            QtWidgets.QMessageBox.critical(None, "Lỗi khởi động API", str(error))
            return 1
        base_url = f"http://127.0.0.1:{server.server_port}"
    window = CipherWindow(form, algorithm, base_url)
    window.show()
    try:
        return app.exec_()
    finally:
        if server:
            server.shutdown()
            server.server_close()
