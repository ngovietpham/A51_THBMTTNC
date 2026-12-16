# Bài 3 · Lập trình giao diện ứng dụng bảo mật

Mục 3.5.1–3.5.3, trang in 101–128. Ba cửa sổ PyQt5 giao tiếp với Flask qua HTTP.

## Mở bài trên máy này

Nhấp đúp **Mo-bai-thuc-hanh.cmd**, rồi nhấn **1** cho Caesar, **2** cho RSA hoặc **3** cho ECC. Trình mở khởi động API trên một cổng cục bộ còn trống và đóng API khi bạn đóng cửa sổ.

| Bài | Thao tác thử | Kết quả đã kiểm tra |
| --- | --- | --- |
| Caesar | Nhập `Abc Xyz!`, đặt khóa 3, bấm **Mã hóa**, xóa ô bản rõ rồi bấm **Giải mã**. | Bản mã là `Def Abc!`. Giải mã khôi phục cả chữ hoa, chữ thường và dấu câu. |
| RSA | Bấm **Tạo cặp khóa**. Mã hóa rồi giải mã `Thông tin HUTECH`. Nhập thông điệp ở cột bên phải, bấm **Ký** rồi **Xác minh**. | Khôi phục đúng bản rõ tiếng Việt. Chữ ký gốc hợp lệ. Đổi một chữ số trong chữ ký rồi xác minh lại sẽ nhận kết quả không hợp lệ. |
| ECC | Bấm **Tạo cặp khóa**, nhập thông điệp, bấm **Ký** rồi **Xác minh**. Sửa một chữ số trong chữ ký và xác minh lại. | Chữ ký gốc hợp lệ. Giao diện phát hiện chữ ký đã sửa. |

Ảnh trong thư mục **ket-qua** ghi lại kết quả chạy thực tế. Hai cặp khóa được lưu riêng tại `cipher/rsa/keys` và `cipher/ecc/keys`. Bấm **Tạo cặp khóa** lần nữa sẽ thay cặp khóa hiện tại của bài tương ứng.

## Chạy riêng API và giao diện

Trong PowerShell tại thư mục này, chạy API bài 3 để dùng với RSA, ECC hoặc Postman.

```powershell
.\.venv\Scripts\python.exe api.py
```

Mở terminal thứ hai ở cùng thư mục và chạy một giao diện.

```powershell
.\.venv\Scripts\python.exe rsa_cipher.py
.\.venv\Scripts\python.exe ecc_cipher.py
```

Các giao diện chạy trực tiếp kết nối tới cổng 5000. Trong Postman, nhập collection ở thư mục `postman` và chạy các request từ trên xuống. Collection tự chuyển bản mã sang request giải mã và chữ ký sang request xác minh.

Caesar dùng hai route `/api/caesar/encrypt` và `/api/caesar/decrypt` của bài 2. Trên máy này API nằm tại `E:\A51_THBMTTNC-git\lab-02\lab-02\api.py`. Nếu chuyển project sang máy khác, đặt biến môi trường `LAB02_DIR` tới thư mục chứa API bài 2, sau đó mở lại trình chạy.

## Môi trường Python

Máy này đã có môi trường ảo tại `.venv`. Khi lấy mã nguồn trên máy khác, chạy trong thư mục `lab-03`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ba thiết kế Qt Designer và mã PyQt5 đã chuyển đổi nằm trong thư mục `ui`. Trên Windows, PyQt5 nạp plugin nền tảng từ môi trường ảo.
