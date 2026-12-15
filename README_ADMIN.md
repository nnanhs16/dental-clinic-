# MOD-11 — Quản trị viên hệ thống

Client PySide6 dùng chung luồng đăng nhập TCP của bản `main`. Tài khoản có vai trò
`SYSTEM_ADMIN` được chuyển vào màn hình quản trị. Quản trị gốc (`is_superuser`)
có toàn quyền MOD-11 và có thể cấp quyền theo chức năng cho quản trị viên
khác. Chỉ quản trị gốc được quản lý các tài khoản quản trị, nhân sự và
quản lý phòng khám. Tài khoản nhân sự và quản lý dùng cùng màn đăng nhập để
mở [quy trình tuyển dụng MOD-10](README_RECRUITMENT.md).

## Cài đặt và chạy

1. Với cơ sở dữ liệu mới, nhập [file SQL chung của nhóm](database/dental_clinic%20%282%29.sql)
   vào cơ sở dữ liệu trống, sau đó chạy `database/mod07_mod09_management.sql`
   để tạo các bảng quản lý còn thiếu. Với cơ sở dữ liệu hiện có, áp dụng
   `database/mod07_mod09_management.sql` và `database/mod11_admin.sql` nếu các
   bảng tương ứng chưa có.
2. Cấu hình thông số kết nối MySQL trong `.env` và cài thư viện bằng `pip install -r requirements.txt`.
3. Đặt mật khẩu mới cho tài khoản quản trị gốc mẫu bằng
   `python -m server.setup_admin admin`. Để tạo quản trị gốc mới, truyền tên tài
   khoản mới và `--email`. Công cụ nhập mật khẩu ẩn trên máy chủ.
4. Để tạo tài khoản quản lý phòng khám trên mỗi database, chạy:

   `python -m server.setup_manager --username Manager --full-name "Manager" --email manager@example.com`.

   Công cụ yêu cầu nhập mật khẩu ẩn, tạo hồ sơ nhân viên tương ứng và không
   ghi mật khẩu mặc định vào code hay SQL. Username và email phải chưa được sử dụng.

5. Chạy Socket Server:

   `python -m server.socket_server`

6. Mở Client bằng lệnh:

   `python -m client.patient_main`

   Client sử dụng luồng đăng nhập TCP chung. Tài khoản có role
   `SYSTEM_ADMIN` được chuyển đến màn hình quản trị hệ thống.

## Phạm vi

| Mã | Chức năng và vị trí trên Client |
| --- | --- |
| MOD-11-01 | Tài khoản. Tìm kiếm, tạo tài khoản nhân viên, sửa, đặt lại mật khẩu, khóa/mở khóa. |
| MOD-11-02 | Vai trò và quyền. Quản trị gốc gán quyền MOD-11 theo từng tài khoản. Ma trận quyền hiển thị quyền hiệu lực theo tài khoản. Máy chủ kiểm tra quyền cho mỗi hành động. |
| MOD-11-03 | Cấu hình. Đặt số mục có thể tải trong danh mục. |
| MOD-11-04 | Danh mục. Thêm, sửa, ngừng sử dụng. Client đã xác thực có thể đọc mục đang hoạt động theo nhóm bằng action `shared_catalog`. |
| MOD-11-05 | Nhật ký. Lọc theo ngày, ID người dùng, hành động và kết quả. Nhật ký không lưu mật khẩu hay session token. |
| MOD-11-06 | Sao lưu và phục hồi. Tạo bản sao SQL, xem thời điểm tạo và phục hồi gần nhất. Phục hồi vào cơ sở dữ liệu riêng, trống. |
| MOD-11-07 | Phiên. Xem hạn phiên, thu hồi các phiên của một tài khoản và sửa thời hạn phiên và chiều dài mật khẩu tối thiểu. Thay đổi thời hạn áp dụng cho lần đăng nhập mới. |
| MOD-11-08 | Vận hành. Hiển thị trạng thái kết nối, phiên bản và giờ MySQL/MariaDB, dung lượng ổ lưu bản sao. |
| MOD-11-09 | Tổng quan. Số tài khoản, phiên, lỗi 24 giờ và thông tin vận hành theo quyền được cấp. |

## Sao lưu và phục hồi

- Cài client và công cụ dump phù hợp với máy chủ. Có thể đặt đường dẫn
  tuyệt đối qua `DENTAL_DUMP_BIN` và `DENTAL_MYSQL_BIN`.
- `DENTAL_BACKUP_DIR` mặc định là `.admin-backups`. Chỉ cho tài khoản chạy
  dịch vụ và người vận hành được phân quyền truy cập thư mục này. Tệp SQL
  chứa dữ liệu phòng khám và thông tin xác thực dạng băm.
- Tạo trước một cơ sở dữ liệu riêng và trống, cấp quyền cần thiết cho tài
  khoản MySQL của dịch vụ rồi đặt `DENTAL_RESTORE_DB` thành tên đó. Tên đích
  phải khác `DB_NAME`. Client yêu cầu nhập tên đích để xác nhận.
- Bản sao chứa bảng và dữ liệu. Kiểm tra bản phục hồi trên cơ sở dữ liệu
  riêng trước khi chuyển cấu hình triển khai. Nếu phục hồi thất bại giữa
  chừng, dùng một cơ sở dữ liệu đích trống cho lần tiếp theo.

### Khóa tạm và sao lưu theo lịch

Mục **Phiên và bảo mật** cho phép đặt số lần sai và thời gian khóa tạm. Mặc
định tài khoản hoạt động bị khóa tạm 15 phút sau 5 lần sai trong khoảng
theo dõi. Chạy lại `database/mod11_admin.sql` để thêm bảng theo dõi trước
khi khởi động phiên bản mới.

Mục **Sao lưu và phục hồi → Lịch sao lưu** đặt giờ theo đồng hồ của cơ sở dữ
liệu. Mặc định lịch tắt. Khi bật, Socket Server sẽ tạo một bản sao SQL mỗi
ngày ở lần kiểm tra đầu tiên từ giờ đã chọn. Màn hình hiển thị kết quả lần
gần nhất. Nếu lần chạy thất bại, quản trị viên có thể sao lưu thủ công sau
khi xử lý nguyên nhân. Bản sao này là bản dump đầy đủ theo lịch. Sao lưu
binlog và phục hồi theo từng thời điểm cần cấu hình ở tầng MySQL/MariaDB.
