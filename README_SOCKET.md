# Dental Clinic - Client/Server TCP Socket

Bản chuyển giao tiếp mạng sang **TCP Socket trực tiếp**. Client không gửi HTTP/HTTPS và không gọi REST API. Socket Server truy cập MySQL trực tiếp bằng PyMySQL.

## Mô hình

`PySide6 Client -> TCP Socket (IP:5000, JSON frame) -> Python Socket Server -> MySQL`

Mỗi gói tin có định dạng: 4 byte độ dài (network byte order) + nội dung JSON UTF-8. Server dùng `bind()`, `listen()`, `accept()` và xử lý từng client bằng thread. Sau đăng nhập, Server cấp session token; các request nghiệp vụ dùng token để Server xác định tài khoản, không tin user ID do Client tự gửi.

## 1. Chuẩn bị MySQL

1. Mở XAMPP, bật MySQL.
2. Vào phpMyAdmin, tạo database `dental_clinic` nếu chưa có.
3. Import [file SQL chung của nhóm](database/dental_clinic%20%282%29.sql) vào database trống đó. File chứa các bảng cho quản lý, phụ tá, tuyển dụng và quản trị hệ thống.

Với database đã có dữ liệu, áp dụng các migration còn thiếu theo [hướng dẫn MOD-10 và MOD-11](README_RECRUITMENT.md), đồng thời chạy `database/migrations/assistant_management_reports.sql` nếu database chưa có các bảng báo cáo/bàn giao phụ tá.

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

Mở màn hình đăng nhập chung bằng `python -m client.main` từ thư mục gốc.
Chọn vai trò khớp với tài khoản rồi nhập tên đăng nhập và mật khẩu. Máy chủ
đối chiếu vai trò với dữ liệu tài khoản trước khi cấp phiên. Các lệnh Client
cũ cũng mở màn hình chung.

Để thử đủ các vai trò, tạo một database cục bộ riêng có tên kết thúc bằng
`_demo`, nhập file SQL chung vào đó, đặt `DB_NAME` trỏ vào database demo rồi
chạy `python -m server.setup_demo_accounts`. Lệnh in danh sách tài khoản
mẫu. Mật khẩu chung của bộ demo là `dental123`. Các tài khoản sẵn có được
kiểm tra và giữ nguyên; nếu trùng tên hoặc mật khẩu, dùng một database demo
mới.

Với database đang dùng, chạy các migration còn thiếu. Để bật các trang Lễ
tân và Điều dưỡng, áp dụng `database/mod02_mod04_migration.sql`. Các tài
khoản thật tiếp tục dùng mật khẩu đã được cấp.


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

## Các phân hệ đã tích hợp

- **Phụ tá:** báo cáo dụng cụ thiếu/hư hỏng, bàn giao nhiều dụng cụ sau ca và báo cáo vật tư. Phụ tá xem lại báo cáo cùng trạng thái xử lý.
- **Chủ phòng khám/Quản lý:** menu **Báo cáo phụ tá** hiển thị báo cáo dụng cụ, lịch sử bàn giao và báo cáo vật tư. Quản lý có thể cập nhật trạng thái và ghi chú xử lý; thay đổi được lưu qua Socket để phụ tá tải lại theo dõi.
- **MOD-07/08/09:** nhân sự/lịch làm việc, dịch vụ/giá, vật tư/đề xuất mua sắm, công việc, báo cáo, hồ sơ hành chính và thông báo.

Tất cả thao tác nghiệp vụ chạy qua TCP Socket JSON tới Server; không dùng REST API. Server kiểm tra session, vai trò và quyền trước khi truy vấn MySQL.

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
- Client đăng nhập dùng `client.patient_main`; cửa sổ sau đăng nhập được chọn theo vai trò.
- Khi cài database mới, import SQL chung trước. Với database cũ, áp dụng migration mô-đun tương ứng trước khi dùng các chức năng mới.
