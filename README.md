# Hệ thống quản lý tuyển dụng & theo dõi hồ sơ ứng tuyển

Ba vai trò: **Ứng viên**, **Nhà tuyển dụng**, **Admin**. BackEnd FastAPI + MySQL, FrontEnd HTML/CSS/JS thuần.

## Cấu trúc

```
.vscode/            cấu hình VS Code
.github/workflows/  CI (GitHub Actions)
docs/               tài liệu: phân tích yêu cầu, ERD, giao diện
BackEnd/
  config/           cấu hình, kết nối CSDL
  controllers/      xử lý yêu cầu (đuôi C)
  middlewares/      xác thực token, phân quyền theo vai trò
  models/           bảng CSDL (SQLAlchemy)
  routes/           khai báo API (đuôi R)
  schemas/          dữ liệu vào / ra
  services/         nghiệp vụ (đăng nhập, token, gửi email)
  db/               schema.sql + setup_db.py
  tests/            unit test
  app.py            file chạy chính
FrontEnd/
  html/ css/ js/ assets/img/
```

## Tiến độ theo Sprint (Jira)

| Sprint | Nội dung                                                                                                                                  | Trạng thái      |
| ------ | ----------------------------------------------------------------------------------------------------------------------------------------- | --------------- |
| 1      | Khởi tạo, CSDL, CI, đăng ký, xác thực email, đăng nhập, refresh token, đăng xuất, đổi mật khẩu, quên và đặt lại mật khẩu, phân quyền RBAC | Hoàn thành 100% |
| 2      | Hồ sơ ứng viên, học vấn/kinh nghiệm/kỹ năng, CV (PDF/DOCX), hồ sơ công ty, đăng/sửa/ẩn/đóng/xóa tin, vị trí & yêu cầu, Admin duyệt tin    | Hoàn thành 100% |
| 3      | Tìm kiếm, lọc việc làm, phân trang, nộp hồ sơ, theo dõi lịch sử, rút đơn, xem CV & xử lý hồ sơ                                            | Hoàn thành 100% |
| 4      | Thông báo, cảnh báo, thống kê, xuất Excel/PDF, quản trị Admin                                                                             | Hoàn thành 100% |
| 5      | Kiểm thử, UAT, triển khai                                                                                                                 | Đã kiểm thử     |

## Cài đặt (mỗi thành viên làm trên máy mình)

Cần: Python 3.10+, XAMPP (hoặc MySQL 8) đã **Start MySQL**.

```bash
git clone https://github.com/MinhTri0320/NhomPython.git
cd NhomPython/BackEnd

python -m venv venv
venv\Scripts\activate                 # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

copy .env.example .env                # macOS/Linux: cp .env.example .env
python db/setup_db.py                 # tạo CSDL (XÓA dữ liệu cũ nếu đã có)
python test.py                        # kiểm tra kết nối
python -m unittest discover -s tests -t . -v   # chạy unit test

uvicorn app:app --reload              # API: http://127.0.0.1:8000  (tài liệu: /docs)
```

Mở thư mục `NhomPython` bằng VS Code, cài extension **Live Server**, bấm chuột phải `FrontEnd/html/login.html` → _Open with Live Server_.
Admin mặc định: `admin@example.com` / `Admin@123` (đổi trong `.env` trước khi chạy `setup_db.py`).

## API Sprint 1

| Method | Đường dẫn                       | Mô tả                                                  | Quyền        |
| ------ | ------------------------------- | ------------------------------------------------------ | ------------ |
| POST   | `/api/auth/register`            | Đăng ký (CANDIDATE hoặc RECRUITER), gửi email xác thực | Công khai    |
| POST   | `/api/auth/verify-email`        | Xác thực email bằng token                              | Công khai    |
| POST   | `/api/auth/resend-verification` | Gửi lại email xác thực                                 | Đã đăng nhập |
| POST   | `/api/auth/login`               | Đăng nhập, nhận access và refresh token                | Công khai    |
| POST   | `/api/auth/refresh`             | Đổi refresh token lấy token mới                        | Công khai    |
| POST   | `/api/auth/logout`              | Đăng xuất (thu hồi refresh token)                      | Công khai    |
| GET    | `/api/auth/me`                  | Thông tin người đang đăng nhập                         | Đã đăng nhập |
| PUT    | `/api/auth/profile`             | Cập nhật thông tin tài khoản                           | Đã đăng nhập |
| POST   | `/api/auth/change-password`     | Đổi mật khẩu cho tài khoản đang đăng nhập              | Đã đăng nhập |
| POST   | `/api/auth/forgot-password`     | Gửi liên kết đặt lại mật khẩu                          | Công khai    |
| POST   | `/api/auth/reset-password`      | Đặt mật khẩu mới bằng token                            | Công khai    |
| GET    | `/api/admin/users`              | Danh sách người dùng hệ thống                          | Admin        |
| PATCH  | `/api/admin/users/{id}/status`  | Khóa hoặc mở khóa tài khoản người dùng                 | Admin        |
| GET    | `/api/admin/stats`              | Thống kê số lượng người dùng & tin tuyển dụng          | Admin        |

## API Sprint 2

| Method                    | Đường dẫn                                       | Mô tả                                                        | Quyền          |
| ------------------------- | ----------------------------------------------- | ------------------------------------------------------------ | -------------- |
| GET / PUT                 | `/api/candidate/profile`                        | Xem & cập nhật thông tin cá nhân ứng viên (TRIS-31)          | Ứng viên       |
| POST                      | `/api/candidate/profile/avatar`                 | Tải lên ảnh đại diện ứng viên (TRIS-31)                      | Ứng viên       |
| POST / PUT / DELETE       | `/api/candidate/educations`                     | Quản lý học vấn (TRIS-35)                                    | Ứng viên       |
| POST / PUT / DELETE       | `/api/candidate/experiences`                    | Quản lý kinh nghiệm làm việc (TRIS-35)                       | Ứng viên       |
| POST / PUT / DELETE       | `/api/candidate/skills`                         | Quản lý kỹ năng (TRIS-35)                                    | Ứng viên       |
| GET / POST / DELETE       | `/api/candidate/cvs`                            | Quản lý & tải lên CV PDF/DOCX (TRIS-39)                      | Ứng viên       |
| PATCH / GET               | `/api/candidate/cvs/{id}/default` · `/download` | Đặt CV mặc định / Tải xuống CV (TRIS-39)                     | Ứng viên       |
| GET / PUT                 | `/api/company/me`                               | Xem & cập nhật hồ sơ công ty (TRIS-43)                       | Nhà tuyển dụng |
| POST                      | `/api/company/me/logo`                          | Tải lên logo công ty (TRIS-43)                               | Nhà tuyển dụng |
| GET / POST / PUT / DELETE | `/api/recruiter/jobs`                           | Đăng, sửa, xóa tin tuyển dụng (TRIS-47, TRIS-51)             | Nhà tuyển dụng |
| PATCH                     | `/api/recruiter/jobs/{id}/status`               | Gửi duyệt, ẩn, hiện lại, đóng tin (TRIS-51)                  | Nhà tuyển dụng |
| POST / PUT / DELETE       | `/api/recruiter/jobs/{id}/positions`            | Quản lý vị trí tuyển dụng (TRIS-55)                          | Nhà tuyển dụng |
| POST / PUT / DELETE       | `/api/recruiter/jobs/{id}/requirements`         | Quản lý yêu cầu công việc (TRIS-55)                          | Nhà tuyển dụng |
| GET / POST                | `/api/admin/jobs` · `/moderate`                 | Danh sách & duyệt/từ chối tin tuyển dụng (TRIS-59)           | Admin          |
| GET                       | `/api/catalog/categories` · `/locations`        | Danh mục ngành nghề & địa điểm                               | Công khai      |
| GET                       | `/api/jobs` · `/api/jobs/{id}`                  | Xem tin tuyển dụng đã được duyệt (tìm kiếm, lọc, phân trang) | Công khai      |

## API Sprint 3

| Method | Đường dẫn                                                    | Mô tả                                                                               | Quyền          |
| ------ | ------------------------------------------------------------ | ----------------------------------------------------------------------------------- | -------------- |
| GET    | `/api/jobs`                                                  | Tìm kiếm từ khóa, lọc ngành/địa điểm/lương/hình thức + phân trang (TRIS-63, 67, 71) | Công khai      |
| GET    | `/api/jobs/{id}`                                             | Xem chi tiết tin tuyển dụng & tăng lượt xem (TRIS-75)                               | Công khai      |
| POST   | `/api/candidate/applications`                                | Nộp hồ sơ ứng tuyển kèm bản sao CV snapshot (TRIS-79)                               | Ứng viên       |
| GET    | `/api/candidate/applications` · `/{id}` · `/by-job/{job_id}` | Theo dõi trạng thái & lịch sử ứng tuyển (TRIS-83)                                   | Ứng viên       |
| POST   | `/api/candidate/applications/{id}/withdraw`                  | Rút đơn ứng tuyển (TRIS-87)                                                         | Ứng viên       |
| GET    | `/api/recruiter/applications` · `/{id}` · `/{id}/cv`         | Danh sách hồ sơ theo từng tin & xem CV ứng viên (TRIS-91)                           | Nhà tuyển dụng |
| PATCH  | `/api/recruiter/applications/{id}/status`                    | Cập nhật trạng thái hồ sơ + ghi chú / lý do từ chối (TRIS-95)                       | Nhà tuyển dụng |

## API Sprint 4

| Method                    | Đường dẫn                                                    | Mô tả                                                         | Quyền          |
| ------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------- | -------------- |
| GET                       | `/api/notifications` · `/unread-count`                       | Lấy danh sách thông báo & đếm số chưa đọc (TRIS-111)          | Đã đăng nhập   |
| PATCH                     | `/api/notifications/{id}/read` · `/read-all`                 | Đánh dấu 1 hoặc tất cả thông báo đã đọc (TRIS-111)            | Đã đăng nhập   |
| POST                      | `/api/notifications/check-alerts`                            | Quét cảnh báo tin sắp hết hạn & hồ sơ quá hạn (TRIS-103, 107) | NTD / Admin    |
| GET                       | `/api/recruiter/dashboard`                                   | Thống kê hiệu quả tuyển dụng & cảnh báo NTD (TRIS-115)        | Nhà tuyển dụng |
| GET                       | `/api/recruiter/reports/export`                              | Xuất báo cáo NTD ra Excel (.xlsx) hoặc PDF (TRIS-123)         | Nhà tuyển dụng |
| GET                       | `/api/admin/dashboard`                                       | Thống kê toàn hệ thống & theo ngành nghề (TRIS-119)           | Admin          |
| GET                       | `/api/admin/reports/export`                                  | Xuất báo cáo Admin ra Excel (.xlsx) hoặc PDF (TRIS-123)       | Admin          |
| GET / PATCH               | `/api/admin/users` · `/{id}` · `/{id}/status` · `/{id}/role` | Xem, tìm kiếm, khóa/mở & đổi vai trò người dùng (TRIS-126)    | Admin          |
| GET / POST / PUT / DELETE | `/api/admin/categories` · `/locations`                       | Quản lý danh mục ngành nghề & địa điểm (TRIS-130)             | Admin          |
| GET / PATCH / DELETE      | `/api/admin/jobs` · `/{id}/status` · `/{id}`                 | Tìm kiếm, ẩn, đóng, xóa trực tiếp tin tuyển dụng (TRIS-134)   | Admin          |
| POST / GET / PATCH        | `/api/jobs/{id}/report` · `/api/admin/reports` · `/{id}`     | Gửi và xử lý báo cáo vi phạm tin tuyển dụng (TRIS-134)        | Đã ĐN / Admin  |

## Email khi phát triển (loại bỏ)

Chưa điền `SMTP_HOST` trong `.env` thì hệ thống **không gửi email thật**, mà in nội dung email (kèm liên kết xác thực / đặt lại mật khẩu) ra cửa sổ đang chạy `uvicorn`. Bạn sao chép liên kết đó dán vào trình duyệt. Muốn gửi thật, điền SMTP (ví dụ Gmail cần "mật khẩu ứng dụng").
Liên kết trong email dùng `FRONTEND_URL` (mặc định `http://127.0.0.1:5500/FrontEnd/html`, đúng với Live Server).

## Làm việc nhóm

- Dữ liệu CSDL không nằm trong Git, chỉ có `db/schema.sql`. Ai đổi schema thì báo nhóm, mọi người chạy lại `python db/setup_db.py`.
- Không commit `.env` và thư mục `venv/`.
- Mỗi người làm trên nhánh riêng: `git checkout -b feature/ten-chuc-nang`, rồi tạo Pull Request. CI sẽ tự kiểm tra code và chạy `schema.sql` trên MySQL 8.
