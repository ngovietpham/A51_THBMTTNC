# Lab 04

Bài 4.6.1–4.6.4, trang in 134–151 của giáo trình. Không gồm mục 4.7.

## Chạy bài

Cần Python 3.11 trở lên. Mở `CAI_DAT.cmd` một lần để tạo môi trường và cài thư viện.
Sau đó mở `CHAY.cmd`, chọn bài cần chạy. Có thể mở nhiều cửa sổ cùng lúc.

| Bài | Server | Client |
|---|---|---|
| Socket AES/RSA | Lựa chọn 1 | Lựa chọn 2, mở hai cửa sổ |
| Trao đổi khóa DH | Lựa chọn 3 | Lựa chọn 4 |
| Hàm băm | Không cần | Lựa chọn 5–9 |
| WebSocket | Lựa chọn 10 | Lựa chọn 11, mở hai cửa sổ |

Dừng server bằng Ctrl+C. Client chat nhập `exit` để thoát.
WebSocket client tự thử kết nối lại sau 3 giây. Hai client nhận cùng một trái cây trong mỗi lần phát, cách nhau 3 giây.

## Chạy bằng terminal

Các lệnh chạy tại thư mục lab-04:
```text
.venv\Scripts\python aes_rsa_socket/server.py
.venv\Scripts\python aes_rsa_socket/client.py
.venv\Scripts\python dh_key_pair/server.py
.venv\Scripts\python dh_key_pair/client.py
.venv\Scripts\python hash/md5_hash.py "abc"
.venv\Scripts\python hash/md5_library.py "abc"
.venv\Scripts\python hash/sha-256.py "abc"
.venv\Scripts\python hash/sha-3.py "abc"
.venv\Scripts\python hash/blake2.py "abc"
.venv\Scripts\python websocket/server.py
.venv\Scripts\python websocket/client.py
```

## Kết quả cần quan sát

1. Socket: chạy server và hai client. Gửi từ client thứ nhất, nhận ở client thứ hai rồi đổi chiều. Có hỗ trợ tiếng Việt và thông điệp dài. RSA-OAEP chuyển khóa phiên, AES-256-GCM mã hóa nội dung.
2. DH: server tạo `dh_key_pair/server_public_key.pem`. Client nhận khóa công khai, gửi lại khóa công khai của mình, hai bên tính khóa chung rồi dùng HKDF-SHA256 tạo khóa AES. Đối chiếu khóa hex hai phía; client đọc được thông điệp bí mật.
3. Băm: hai cách tính MD5 phải cùng kết quả. Với `abc`, MD5 là `900150983cd24fb0d6963f7d28e17f72`. SHA-256, SHA3-256 và Blake2b lần lượt cho 64, 64, 128 ký tự hex.
4. WebSocket: cả hai client nhận tên trái cây sau mỗi 3 giây.

`md5_hash.py` tự thực hiện MD5 bằng các phép toán số nguyên, không gọi thư viện băm.
Ví dụ MD5 trong sách có chỗ không khớp thuật toán chuẩn, nên kết quả được đối chiếu bằng hashlib.
DH dùng nhóm MODP 2048-bit tiêu chuẩn, tránh phải tạo số nguyên tố mỗi lần chạy:
https://www.rfc-editor.org/rfc/rfc3526.html#section-3

Các ví dụ chạy trên localhost, chưa có bước xác thực danh tính máy chủ. MD5 chỉ dùng cho bài học.
Không lưu khóa riêng ra file. File PEM trong thư mục DH là khóa công khai.

## Kiểm thử

Mở `KIEM_TRA.cmd` hoặc chạy `.venv\Scripts\python kiem_tra.py`.
Dùng `python kiem_tra.py --offline` để chỉ kiểm tra các phần không mở cổng mạng.
Các file môi trường, cache và PEM sinh ra đã được loại khỏi Git qua .gitignore.
\nBộ kiểm thử có một phép thử chat bằng kênh trong bộ nhớ để kiểm tra chia gói và mã hóa hai chiều; phép thử này không thay thế kiểm tra TCP thật.\n