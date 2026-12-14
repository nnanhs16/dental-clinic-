# MOD-10 — Nhân viên Nhân sự

MOD-10 dùng màn đăng nhập chung của Dental Care và gửi yêu cầu tới Socket Server. Giao diện tuyển dụng dùng cùng thanh điều hướng với MOD-11. Hai vai trò dùng chung nội dung hồ sơ. Nhân sự mở từ Client Tuyển dụng, quản lý mở mục **Duyệt hồ sơ ứng viên** trong cửa sổ Điều hành.

## Cài đặt

1. Nếu cài mới, nhập `database/dental_clinic (1).sql`. Với cơ sở dữ liệu hiện có, giữ dữ liệu và chỉ áp dụng các migration còn thiếu.
2. Áp dụng `database/mod07_mod09_management.sql`, `database/mod11_admin.sql` và `database/mod10_recruitment.sql`. Migration quản lý tạo bảng điều hành còn thiếu và không nhập dữ liệu mẫu.
3. Thiết lập tài khoản quản trị gốc theo [README_ADMIN.md](README_ADMIN.md). Từ **Tài khoản và vai trò**, tạo tài khoản **HR_STAFF** và **CLINIC_MANAGER** hoặc **CLINIC_OWNER**.
4. Chạy `python -m server.socket_server` và `python -m client.patient_main`. Vai trò trong tài khoản xác định màn hình sau khi đăng nhập.

## Quy trình

- **Nhân sự** tạo và sửa hồ sơ ứng viên, tìm kiếm và lọc theo trạng thái, xếp lịch, ghi kết quả phỏng vấn và chuyển hồ sơ đạt cho quản lý.
- Lịch phỏng vấn dùng khung 30 phút bắt đầu lúc :00 hoặc :30 theo giờ máy chủ. Mỗi nhân viên nhân sự có một lịch trong một khung giờ. Có thể ghi kết quả từ giờ bắt đầu phỏng vấn.
- **Quản lý hoặc chủ phòng khám** chỉ thấy các hồ sơ đã chuyển duyệt và lịch sử quyết định. Màn hình cho phép duyệt hoặc từ chối. Khi từ chối cần ghi lý do.
- **Quản trị hệ thống** làm việc trong MOD-11. Chỉ quản trị gốc được tạo, sửa hoặc đổi vai trò cho tài khoản quản trị, nhân sự và quản lý. Quyền MOD-11 được cấp theo nhóm chức năng và được kiểm tra trên máy chủ.
- Nhật ký lưu người thực hiện, hành động, kết quả và mã hồ sơ. Nội dung hồ sơ không nằm trong nhật ký. Màn hình chi tiết đọc lịch sử chuyển trạng thái từ bảng `recruitment_candidate_events`. Chạy lại migration MOD-10 để bổ sung bảng này vào cơ sở dữ liệu đã cài. Hồ sơ cũ được giữ và lịch sử bắt đầu từ lần thao tác sau khi cập nhật.

## Tích hợp cửa sổ Quản lý

Client dùng các màn hình và nghiệp vụ điều hành từ commit
[`1c44dd9`](https://github.com/nnanhs16/dental-clinic-/commit/1c44dd90a63b596b9130e7d40809459a5440d3ad).
Tài khoản **CLINIC_MANAGER** hoặc **CLINIC_OWNER** đăng nhập một lần, vào
**Duyệt hồ sơ ứng viên** từ menu bên trái và có thể quay lại Dashboard Quản
lý mà vẫn dùng cùng phiên. Nhân sự tuyển dụng chỉ dùng Client MOD-10.

Tài khoản đặc quyền được quản lý ở MOD-11. Chủ phòng khám có thể sửa hồ sơ
và vai trò của nhân viên thông thường ở mục Nhân sự. Việc tạo hoặc khóa
tài khoản không nằm trong quyền của Chủ phòng khám.
