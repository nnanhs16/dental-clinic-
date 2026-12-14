# MOD-10 — Nhân viên Nhân sự

MOD-10 dùng màn đăng nhập chung của Dental Care và gửi yêu cầu tới Socket Server. Giao diện tuyển dụng dùng cùng thanh điều hướng với MOD-11. Hai vai trò dùng chung nội dung hồ sơ. Nhân sự mở từ Client Tuyển dụng, quản lý mở mục **Duyệt hồ sơ ứng viên** trong cửa sổ Điều hành.

## Cài đặt

1. Nếu cài mới, nhập [file SQL chung của nhóm](database/dental_clinic%20%282%29.sql)
   vào một cơ sở dữ liệu trống. File đã có bảng Quản lý, Tuyển dụng và Quản trị hệ thống.
2. Nếu đã có dữ liệu, chạy các migration cần thiết vào cơ sở dữ liệu hiện có:
   `database/mod07_mod09_management.sql` cho cửa sổ Quản lý,
   `database/mod10_recruitment.sql` cho hồ sơ và lịch sử tuyển dụng,
   `database/mod11_admin.sql` cho cấu hình, quyền và nhật ký quản trị.
   Các migration tạo bảng còn thiếu. Để có hồ sơ hiển thị trong hàng chờ, nhân sự
   tạo ứng viên, ghi kết quả đạt và chuyển hồ sơ cho quản lý.
3. Thiết lập tài khoản quản trị gốc theo [README_ADMIN.md](README_ADMIN.md). Từ **Tài khoản và vai trò**, tạo tài khoản **HR_STAFF** và **CLINIC_MANAGER** hoặc **CLINIC_OWNER**.
4. Chạy `python -m server.socket_server` và `python -m client.main` và chọn vai trò Nhân sự tuyển dụng, Quản lý hoặc Chủ phòng khám theo tài khoản.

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

Trong mục **Duyệt hồ sơ ứng viên**, Chủ phòng khám có thể mở **Quyền duyệt
hồ sơ** để cấp hoặc thu hồi quyền tuyển dụng của từng tài khoản quản lý đang
hoạt động. Quản lý hiện có mặc định giữ quyền duyệt đến khi Chủ phòng khám
thay đổi. Quyền này chỉ áp dụng cho hồ sơ đã chuyển duyệt. Các tài khoản đặc
quyền, mật khẩu và nhóm chức năng MOD-11 tiếp tục do Quản trị hệ thống quản lý.
Chạy lại migration MOD-10 khi nâng cấp để tạo bảng lưu quyền.

### Hồ sơ, lịch và phê duyệt

MOD-10 có ba mục trong cùng Client. **Hồ sơ ứng viên** tiếp nhận và cập nhật
hồ sơ. **Lịch phỏng vấn** xem theo tuần, đổi lịch và ghi nhận kết quả.
**Theo dõi phê duyệt** chuyển hồ sơ đạt và theo dõi quyết định của quản lý.

Trong MOD-11, tạo danh mục **Vị trí tuyển dụng** để Nhân sự chọn vị trí đang
sử dụng. Có thể tạo danh mục **Phòng phỏng vấn** để chọn nhanh địa điểm.
Người phỏng vấn được chọn trong danh sách nhân viên đang hoạt động. Máy
chủ kiểm tra cả người và địa điểm trong cùng khung 30 phút.

Chủ phòng khám dùng **Quyền quản lý** để cấp hoặc thu hồi ba nhóm quyền
của quản lý: tuyển dụng, theo dõi hoạt động và vật tư. Quyền trên tài khoản
quản trị tiếp tục thuộc MOD-11. Chạy lại migration MOD-10 để thêm các bảng
đặt phòng và phân quyền quản lý.
