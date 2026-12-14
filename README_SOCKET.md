# Dental Clinic - Client/Server TCP Socket

Bản chuyển giao tiếp mạng sang **TCP Socket trực tiếp**. Client không gửi HTTP/HTTPS và không gọi REST API. Socket Server truy cập MySQL trực tiếp bằng PyMySQL.

## Mô hình

`PySide6 Client -> TCP Socket (IP:5000, JSON frame) -> Python Socket Server -> MySQL`

Mỗi gói tin có định dạng: 4 byte độ dài (network byte order) + nội dung JSON UTF-8. Server dùng `bind()`, `listen()`, `accept()` và xử lý từng client bằng thread. Sau đăng nhập, Server cấp session token; các request nghiệp vụ dùng token để Server xác định tài khoản, không tin user ID do Client tự gửi.

## 1. Chuẩn bị MySQL

1. Mở XAMPP, bật MySQL.
2. Vào phpMyAdmin, tạo database `dental_clinic` nếu chưa có.
3. Import [file SQL chung](database/dental_clinic%20%285%29.sql) vào database trống đó.

Với database đã có dữ liệu, chạy các migration cần thiết để bổ sung bảng:
`database/mod07_mod09_management.sql` cho Quản lý,
`database/mod10_recruitment.sql` cho Tuyển dụng và
`database/mod11_admin.sql` cho Quản trị hệ thống.
Các migration dùng `CREATE TABLE IF NOT EXISTS` và giữ nguyên bản ghi hiện có.

## 2. Cấu hình Server

Tạo file `.env` ở thư mục gốc bằng cách copy `.env.example`, rồi sửa DB_USER/DB_PASSWORD cho MySQL của máy Server.

Cài thư viện (dùng venv của project):

```bash
pip install -r requirements.txt
```

Chạy tại thư mục gốc project:

```bash
python -m server.socket_server
```

Trên Windows có thể chạy `run_socket_server.bat`.

Server sẽ in IP IPv4, port 5000, trạng thái chờ kết nối, client IP, action/gói tin nhận được và response.

## 3. Chạy Client

Mở terminal thứ hai tại thư mục gốc:

```bash
python -m client.patient_main
```

Trên Windows có thể chạy `run_patient_client.bat`.

### Chạy Client ở máy khác trong cùng mạng LAN

1. Trên máy Server xem IP IPv4 bằng `ipconfig` (ví dụ `192.168.1.20`).
2. Trên máy Client tạo `.env` tại thư mục gốc hoặc đặt biến môi trường:

```cmd
set DENTAL_SERVER_HOST=192.168.1.20
set DENTAL_SERVER_PORT=5000
python -m client.patient_main
```

3. Cho phép TCP port 5000 qua Windows Firewall trên máy Server.
4. Server phải bind `0.0.0.0` (mặc định), không bind `127.0.0.1` nếu client là máy khác.

## Luồng demo chính (phân hệ bệnh nhân)

1. Bật MySQL trong XAMPP và chạy `python -m server.socket_server`.
2. Mở Client bệnh nhân bằng `python -m client.patient_main`.
3. Bệnh nhân đăng nhập/đăng ký; Client đóng gói yêu cầu JSON và gửi qua TCP Socket đến IP:5000.
4. Server nhận gói tin, xác thực session và xử lý nghiệp vụ (hồ sơ, bác sĩ, dịch vụ, đặt lịch, lịch sử khám, đánh giá).
5. Server truy vấn/cập nhật MySQL trực tiếp, đóng gói kết quả JSON và trả về Client qua Socket.
6. Client hiển thị kết quả trên giao diện bệnh nhân.

## Gói tin minh họa

```json
{
  "action": "services",
  "data": {"search": null, "category": null},
  "user_id": null
}
```

## Lưu ý

- Tài khoản đăng nhập cũ dùng mật khẩu hash Django PBKDF2; Socket Server kiểm tra hash này tương thích trực tiếp, không cần chạy Django.
- Khi đăng ký mới, Socket Server tạo hash PBKDF2 và thêm `users` + `patients`.
- `client/main.py` là cửa sổ quản trị placeholder hiện có; luồng đăng nhập bệnh nhân đang chạy bằng `client.patient_main`.
- Bản này chỉ chuyển phần Client bệnh nhân sang TCP Socket; không bao gồm phân hệ lễ tân, quản trị hoặc các phân hệ của thành viên khác.
