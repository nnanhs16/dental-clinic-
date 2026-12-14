# Dental Clinic - Client/Server TCP Socket

Bản chuyển giao tiếp mạng sang **TCP Socket trực tiếp**. Client không gửi HTTP/HTTPS và không gọi REST API. Socket Server truy cập MySQL trực tiếp bằng PyMySQL.

## Mô hình

`PySide6 Client -> TCP Socket (IP:5000, JSON frame) -> Python Socket Server -> MySQL`

Mỗi gói tin có định dạng: 4 byte độ dài (network byte order) + nội dung JSON UTF-8. Server dùng `bind()`, `listen()`, `accept()` và xử lý từng client bằng thread. Sau đăng nhập, Server cấp session token; các request nghiệp vụ dùng token để Server xác định tài khoản, không tin user ID do Client tự gửi.

## 1. Database dùng chung

Nhóm chọn một máy chạy Socket Server và một database chung. Database có thể
ở cùng máy với Socket Server hoặc trên máy chủ database riêng. Mỗi máy Client
chỉ cần kết nối Socket Server.

- Nếu đã có database của nhóm, giữ dữ liệu hiện có và chạy một lần các
  migration còn thiếu trong `database/`. Ưu tiên áp dụng
  `mod02_mod04_migration.sql`, `mod07_mod09_management.sql`,
  `mod10_recruitment.sql`, `mod11_admin.sql` và
  `migrations/assistant_management_reports.sql` nếu chưa chạy.
- Nếu tạo database trống mới, nhập [file SQL chung của nhóm](database/dental_clinic%20%282%29.sql)
  một lần trên máy chủ. Các máy Client dùng ngay dữ liệu được lưu tại đây.
- Git chứa file SQL và migration để cài đặt. Database đang chạy, bản sao
  lưu và thông tin kết nối thật nằm trên máy của nhóm.

## 2. Máy chạy Socket Server

Sao chép `.env.server.example` thành `.env` tại thư mục gốc. Điền host, cổng,
tên database dùng chung, tài khoản và mật khẩu đã được cấp cho Socket Server.
Nếu các máy khác cần truy cập, cho phép TCP cổng Socket trên mạng nội bộ.

```bash
pip install -r requirements.txt
python -m server.socket_server
```

## 3. Máy chạy Client

Sao chép `.env.client.example` thành `.env`. Đặt `DENTAL_SERVER_HOST` thành IP
của **máy chạy Socket Server** và đặt cổng cho khớp. Client không cần cài
MySQL/MariaDB, nhập SQL hoặc biết mật khẩu database.

```bash
pip install -r requirements.txt
python -m client.main
```

Chọn vai trò khớp với tài khoản đã được cấp. Máy chủ kiểm tra vai trò trước
khi cấp phiên đăng nhập. Các Client trỏ cùng Socket Server sẽ thấy dữ liệu
mới khi tải lại màn hình.

Bộ tài khoản mẫu `dental123` dành cho database cục bộ riêng có hậu tố
`_demo`; có thể tạo bằng `python -m server.setup_demo_accounts` trên máy demo.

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
