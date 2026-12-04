"""Nạp dữ liệu mẫu cho các công ty đối tác và tin tuyển dụng còn thiếu theo từng ngành nghề.

Chạy trong thư mục BackEnd (đã bật venv):
    python db/seed_jobs.py

Script chạy an toàn nhiều lần (idempotent): chỉ thêm công ty / tin chưa tồn tại,
không xóa hay ghi đè tài khoản và dữ liệu hiện có.
"""
from datetime import date, datetime, timedelta
import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

import models  # noqa: F401, E402
from config.database import SessionLocal, engine  # noqa: E402
from models.catalog import Category, Location  # noqa: E402
from models.company import Company  # noqa: E402
from models.job import Job, JobModeration, JobPosition, JobRequirement  # noqa: E402
from models.role import ADMIN, RECRUITER, Role  # noqa: E402
from models.user import User  # noqa: E402
from services.security import hash_password  # noqa: E402


SEED_RECRUITERS = [
    {
        "email": "hr@novatech.vn",
        "full_name": "Nguyễn Hoàng Nam",
        "company": {
            "name": "Công ty Cổ phần Công nghệ NovaTech",
            "address": "Quận 1, TP. Hồ Chí Minh",
            "website": "https://novatech.vn",
            "description": (
                "NovaTech phát triển nền tảng phần mềm doanh nghiệp, ứng dụng web hiện đại "
                "và giải pháp chuyển đổi số cho khách hàng trong và ngoài nước."
            ),
        },
    },
    {
        "email": "hr@minhphat.vn",
        "full_name": "Lê Thị Thu Hà",
        "company": {
            "name": "Công ty TNHH Thương mại & Dịch vụ Minh Phát",
            "address": "Quận Cầu Giấy, Hà Nội",
            "website": "https://minhphat.vn",
            "description": (
                "Minh Phát cung cấp giải pháp phân phối B2B, phát triển kênh bán hàng "
                "và dịch vụ tư vấn doanh nghiệp trên toàn quốc."
            ),
        },
    },
    {
        "email": "hr@pixelmedia.vn",
        "full_name": "Phạm Quang Huy",
        "company": {
            "name": "Công ty TNHH Truyền thông Sáng tạo Pixel",
            "address": "Quận 3, TP. Hồ Chí Minh",
            "website": "https://pixelmedia.vn",
            "description": (
                "Pixel Media là agency chuyên về truyền thông thương hiệu, performance marketing, "
                "thiết kế sản phẩm số và sản xuất nội dung đa nền tảng."
            ),
        },
    },
    {
        "email": "hr@vietan-audit.vn",
        "full_name": "Trần Ngọc Lan",
        "company": {
            "name": "Công ty TNHH Kiểm toán & Tư vấn Tài chính Việt An",
            "address": "Quận Đống Đa, Hà Nội",
            "website": "https://vietan-audit.vn",
            "description": (
                "Việt An cung cấp dịch vụ kế toán, kiểm toán độc lập, kiểm toán nội bộ "
                "và tư vấn quản trị tài chính chuẩn mực cho doanh nghiệp vừa và lớn."
            ),
        },
    },
    {
        "email": "hr@edubright.vn",
        "full_name": "Vũ Minh Đức",
        "company": {
            "name": "Hệ thống Giáo dục Quốc tế EduBright",
            "address": "Quận Ba Đình, Hà Nội",
            "website": "https://edubright.vn",
            "description": (
                "EduBright đào tạo ngoại ngữ học thuật, kỹ năng nghề nghiệp và chương trình "
                "phát triển năng lực đội ngũ cho học viên và doanh nghiệp."
            ),
        },
    },
    {
        "email": "hr@daiviet-tech.vn",
        "full_name": "Đỗ Văn Hùng",
        "company": {
            "name": "Công ty Cổ phần Cơ khí & Tự động hóa Đại Việt",
            "address": "TP. Thuận An, Bình Dương",
            "website": "https://daiviet-tech.vn",
            "description": (
                "Đại Việt thiết kế, lắp đặt dây chuyền tự động hóa công nghiệp, hệ thống PLC/SCADA "
                "và kiểm soát chất lượng sản xuất theo tiêu chuẩn ISO."
            ),
        },
    },
    {
        "email": "hr@tamanpharma.vn",
        "full_name": "Nguyễn Thị Mai Anh",
        "company": {
            "name": "Công ty Cổ phần Dược phẩm Tâm An",
            "address": "Quận 10, TP. Hồ Chí Minh",
            "website": "https://tamanpharma.vn",
            "description": (
                "Dược phẩm Tâm An phân phối dược phẩm, thực phẩm bảo vệ sức khỏe và vận hành "
                "hệ thống nhà thuốc chuẩn GPP tại nhiều tỉnh thành."
            ),
        },
    },
    {
        "email": "hr@namphuong-logistics.vn",
        "full_name": "Bùi Quốc Khánh",
        "company": {
            "name": "Công ty TNHH Logistics & Dịch vụ Nam Phương",
            "address": "TP. Biên Hòa, Đồng Nai",
            "website": "https://namphuong-logistics.vn",
            "description": (
                "Nam Phương cung cấp dịch vụ vận tải đa phương thức, thủ tục hải quan, "
                "kho bãi và chăm sóc khách hàng chuỗi cung ứng."
            ),
        },
    },
]


SEED_JOBS = [
    # 1. Công nghệ thông tin (+2, cộng với tin có sẵn thành 3)
    {
        "company_email": "hr@novatech.vn",
        "category_slug": "cong-nghe-thong-tin",
        "location_slug": "tp-ho-chi-minh",
        "title": "Kỹ sư Frontend React / TypeScript",
        "job_type": "FULL_TIME",
        "salary_min": 18_000_000,
        "salary_max": 30_000_000,
        "quantity": 2,
        "deadline_days": 45,
        "offset_hours": 4,
        "description": (
            "Tham gia phát triển giao diện web cho các sản phẩm SaaS B2B bằng React và TypeScript. "
            "Phối hợp chặt chẽ với đội UI/UX và Backend để tối ưu hiệu năng, khả năng tái sử dụng "
            "component và trải nghiệm người dùng trên đa thiết bị."
        ),
        "benefits": (
            "Lương tháng 13 và thưởng hiệu suất theo quý; đóng BHXH đầy đủ; "
            "hỗ trợ thiết bị làm việc và ngân sách học tập 5 triệu/năm; làm việc linh hoạt hybrid."
        ),
        "positions": [
            ("Frontend Developer (React/TypeScript)", 2),
        ],
        "requirements": [
            ("SKILL", "Thành thạo ReactJS, TypeScript, HTML5/CSS3 và RESTful API", True),
            ("EXPERIENCE", "Từ 1.5 năm kinh nghiệm phát triển ứng dụng web Frontend", True),
            ("SKILL", "Quen thuộc Git, tối ưu bundle và responsive design", True),
            ("LANGUAGE", "Đọc hiểu tài liệu kỹ thuật tiếng Anh tốt", False),
        ],
    },
    {
        "company_email": "hr@novatech.vn",
        "category_slug": "cong-nghe-thong-tin",
        "location_slug": "remote",
        "title": "Chuyên viên Kiểm thử Phần mềm (QA / Tester)",
        "job_type": "FULL_TIME",
        "salary_min": 12_000_000,
        "salary_max": 20_000_000,
        "quantity": 2,
        "deadline_days": 50,
        "offset_hours": 8,
        "description": (
            "Phân tích tài liệu yêu cầu, lập test plan và viết test case cho hệ thống web và API. "
            "Thực hiện kiểm thử chức năng, hồi quy, kiểm thử API bằng Postman và theo dõi xử lý lỗi "
            "trên Jira cùng đội ngũ phát triển."
        ),
        "benefits": (
            "Làm việc từ xa toàn thời gian; phụ cấp internet và thiết bị; "
            "khám sức khỏe định kỳ hàng năm và thưởng dự án."
        ),
        "positions": [
            ("Manual QA / API Tester", 2),
        ],
        "requirements": [
            ("EXPERIENCE", "Tối thiểu 1 năm kinh nghiệm kiểm thử phần mềm Web hoặc Mobile", True),
            ("SKILL", "Sử dụng thành thạo Postman, SQL cơ bản để kiểm tra dữ liệu", True),
            ("DEGREE", "Tốt nghiệp Cao đẳng/Đại học chuyên ngành CNTT hoặc tương đương", True),
            ("OTHER", "Cẩn thận, tư duy phản biện tốt và chủ động trong công việc từ xa", False),
        ],
    },
    # 2. Kinh doanh / Bán hàng (3 tin)
    {
        "company_email": "hr@minhphat.vn",
        "category_slug": "kinh-doanh-ban-hang",
        "location_slug": "ha-noi",
        "title": "Nhân viên Kinh doanh B2B (Sales Executive)",
        "job_type": "FULL_TIME",
        "salary_min": 12_000_000,
        "salary_max": 25_000_000,
        "quantity": 3,
        "deadline_days": 40,
        "offset_hours": 10,
        "description": (
            "Tìm kiếm, tiếp cận và tư vấn giải pháp cung ứng sản phẩm cho khách hàng doanh nghiệp. "
            "Lập báo giá, đàm phán hợp đồng, theo dõi tiến độ giao nhận và duy trì mối quan hệ lâu dài "
            "nhằm đạt chỉ tiêu doanh số tháng/quý."
        ),
        "benefits": (
            "Lương cứng cạnh tranh + hoa hồng theo doanh số không giới hạn; "
            "phụ cấp xăng xe, điện thoại và công tác phí; đào tạo kỹ năng đàm phán B2B."
        ),
        "positions": [
            ("Chuyên viên Kinh doanh B2B", 3),
        ],
        "requirements": [
            ("EXPERIENCE", "Có từ 1 năm kinh nghiệm bán hàng B2B hoặc tư vấn giải pháp doanh nghiệp", True),
            ("SKILL", "Kỹ năng giao tiếp, thuyết trình, đàm phán và quản lý CRM tốt", True),
            ("DEGREE", "Tốt nghiệp Cao đẳng/Đại học khối Kinh tế, Quản trị kinh doanh", False),
        ],
    },
    {
        "company_email": "hr@minhphat.vn",
        "category_slug": "kinh-doanh-ban-hang",
        "location_slug": "tp-ho-chi-minh",
        "title": "Chuyên viên Phát triển Thị trường",
        "job_type": "FULL_TIME",
        "salary_min": 15_000_000,
        "salary_max": 28_000_000,
        "quantity": 2,
        "deadline_days": 55,
        "offset_hours": 14,
        "description": (
            "Khảo sát thị trường khu vực phía Nam, xây dựng mạng lưới đại lý và đối tác phân phối mới. "
            "Phân tích đối thủ cạnh tranh, đề xuất chính sách bán hàng và phối hợp bộ phận Marketing "
            "triển khai các chương trình thúc đẩy doanh thu."
        ),
        "benefits": (
            "Thu nhập hấp dẫn gồm lương cơ bản và thưởng KPI mở rộng điểm bán; "
            "BHXH đầy đủ, bảo hiểm sức khỏe bổ sung và du lịch công ty hàng năm."
        ),
        "positions": [
            ("Business Development Executive", 2),
        ],
        "requirements": [
            ("EXPERIENCE", "Tối thiểu 2 năm kinh nghiệm phát triển thị trường hoặc kênh đại lý", True),
            ("SKILL", "Phân tích số liệu bán hàng, lập kế hoạch mở rộng địa bàn", True),
            ("OTHER", "Sẵn sàng đi công tác tỉnh khi có kế hoạch triển khai thị trường", True),
        ],
    },
    {
        "company_email": "hr@minhphat.vn",
        "category_slug": "kinh-doanh-ban-hang",
        "location_slug": "da-nang",
        "title": "Thực tập sinh Kinh doanh & Tư vấn Khách hàng",
        "job_type": "INTERN",
        "salary_min": 4_000_000,
        "salary_max": 7_000_000,
        "quantity": 4,
        "deadline_days": 30,
        "offset_hours": 18,
        "description": (
            "Hỗ trợ đội ngũ kinh doanh chăm sóc khách hàng tiềm năng qua điện thoại và email, "
            "cập nhật dữ liệu lên hệ thống CRM, chuẩn bị tài liệu giới thiệu sản phẩm và tham gia "
            "các buổi gặp gỡ khách hàng thực tế cùng mentor."
        ),
        "benefits": (
            "Trợ cấp thực tập hàng tháng + thưởng nóng khi có hợp đồng; "
            "xác nhận dấu thực tập và cơ hội trở thành nhân viên chính thức sau 3 tháng."
        ),
        "positions": [
            ("Thực tập sinh Kinh doanh", 4),
        ],
        "requirements": [
            ("DEGREE", "Sinh viên năm cuối hoặc mới tốt nghiệp các ngành Kinh tế, Thương mại", True),
            ("SKILL", "Giọng nói rõ ràng, tự tin giao tiếp và sử dụng tốt tin học văn phòng", True),
            ("OTHER", "Tham gia làm việc tối thiểu 4 ngày/tuần trong 3 tháng", True),
        ],
    },
    # 3. Marketing / Truyền thông (3 tin)
    {
        "company_email": "hr@pixelmedia.vn",
        "category_slug": "marketing-truyen-thong",
        "location_slug": "tp-ho-chi-minh",
        "title": "Chuyên viên Digital Marketing (Performance Ads)",
        "job_type": "FULL_TIME",
        "salary_min": 15_000_000,
        "salary_max": 24_000_000,
        "quantity": 2,
        "deadline_days": 42,
        "offset_hours": 20,
        "description": (
            "Lập kế hoạch, cài đặt và tối ưu chiến dịch quảng cáo trả phí trên Google Ads, Meta Ads "
            "và TikTok Ads. Theo dõi chỉ số CPA, ROAS, tỷ lệ chuyển đổi và phối hợp đội Content/Design "
            "để thử nghiệm A/B nâng cao hiệu quả chiến dịch."
        ),
        "benefits": (
            "Thưởng theo hiệu suất chiến dịch; ngân sách tham gia khóa học chuyên sâu; "
            "môi trường agency trẻ trung, đánh giá tăng lương 2 lần/năm."
        ),
        "positions": [
            ("Performance Marketing Specialist", 2),
        ],
        "requirements": [
            ("EXPERIENCE", "Từ 1.5 năm kinh nghiệm chạy quảng cáo đa kênh với ngân sách thực tế", True),
            ("SKILL", "Thành thạo Google Analytics 4, Meta Business Suite, Google Tag Manager", True),
            ("SKILL", "Tư duy phân tích số liệu và tối ưu phễu chuyển đổi", True),
        ],
    },
    {
        "company_email": "hr@pixelmedia.vn",
        "category_slug": "marketing-truyen-thong",
        "location_slug": "ha-noi",
        "title": "Nhân viên Content Marketing & Social Media",
        "job_type": "FULL_TIME",
        "salary_min": 10_000_000,
        "salary_max": 16_000_000,
        "quantity": 2,
        "deadline_days": 38,
        "offset_hours": 24,
        "description": (
            "Xây dựng kế hoạch nội dung hàng tháng và viết bài cho website chuẩn SEO, Fanpage, TikTok "
            "và LinkedIn. Phối hợp quay dựng video ngắn, cập nhật xu hướng mạng xã hội để gia tăng "
            "tương tác tự nhiên và độ nhận diện thương hiệu."
        ),
        "benefits": (
            "Lương cứng + thưởng sáng tạo nội dung viral; nghỉ phép năm đầy đủ; "
            "team building định kỳ và pantry miễn phí."
        ),
        "positions": [
            ("Content & Social Executive", 2),
        ],
        "requirements": [
            ("EXPERIENCE", "Có ít nhất 1 năm kinh nghiệm viết content đa kênh hoặc quản trị fanpage", True),
            ("SKILL", "Nắm vững kỹ thuật viết bài chuẩn SEO, lập lịch nội dung và kịch bản video ngắn", True),
            ("OTHER", "Có portfolio các bài viết hoặc kênh đã từng triển khai", False),
        ],
    },
    {
        "company_email": "hr@pixelmedia.vn",
        "category_slug": "marketing-truyen-thong",
        "location_slug": "remote",
        "title": "Cộng tác viên Truyền thông & Viết bài PR",
        "job_type": "FREELANCE",
        "salary_min": 6_000_000,
        "salary_max": 10_000_000,
        "quantity": 3,
        "deadline_days": 60,
        "offset_hours": 28,
        "description": (
            "Thực hiện viết bài PR báo chí, thông cáo báo chí, bài phân tích chuyên sâu và kịch bản "
            "truyền thông theo từng dự án của khách hàng. Làm việc linh hoạt theo tiến độ bàn giao."
        ),
        "benefits": (
            "Thanh toán nhuận bút minh bạch theo bài/dự án; làm việc hoàn toàn trực tuyến; "
            "cơ hội hợp tác dài hạn với nhiều nhãn hàng lớn."
        ),
        "positions": [
            ("Cộng tác viên PR & Biên tập", 3),
        ],
        "requirements": [
            ("SKILL", "Khả năng hành văn mạch lạc, chuẩn tiếng Việt và biên tập bài PR báo chí", True),
            ("EXPERIENCE", "Đã có sản phẩm bài viết đăng tải trên báo điện tử hoặc blog chuyên ngành", True),
            ("OTHER", "Đảm bảo đúng deadline cam kết theo từng brief", True),
        ],
    },
    # 4. Kế toán / Kiểm toán (2 tin)
    {
        "company_email": "hr@vietan-audit.vn",
        "category_slug": "ke-toan-kiem-toan",
        "location_slug": "ha-noi",
        "title": "Kế toán Tổng hợp",
        "job_type": "FULL_TIME",
        "salary_min": 15_000_000,
        "salary_max": 22_000_000,
        "quantity": 1,
        "deadline_days": 48,
        "offset_hours": 30,
        "description": (
            "Kiểm tra, hạch toán các nghiệp vụ kinh tế phát sinh, đối chiếu công nợ và quản lý chứng từ "
            "kế toán theo quy định. Lập báo cáo thuế định kỳ (GTGT, TNDN, TNCN), báo cáo tài chính tháng/quý/năm "
            "và làm việc với cơ quan thuế khi quyết toán."
        ),
        "benefits": (
            "Lương tháng 13 + thưởng quyết toán năm; đóng đầy đủ BHXH/BHYT/BHTN; "
            "hỗ trợ ăn trưa và đào tạo cập nhật chính sách thuế mới."
        ),
        "positions": [
            ("Kế toán Tổng hợp", 1),
        ],
        "requirements": [
            ("DEGREE", "Tốt nghiệp Đại học chuyên ngành Kế toán, Kiểm toán hoặc Tài chính", True),
            ("EXPERIENCE", "Tối thiểu 2 năm kinh nghiệm tại vị trí Kế toán tổng hợp", True),
            ("SKILL", "Thành thạo phần mềm MISA, Excel nâng cao và quy định pháp luật thuế hiện hành", True),
        ],
    },
    {
        "company_email": "hr@vietan-audit.vn",
        "category_slug": "ke-toan-kiem-toan",
        "location_slug": "tp-ho-chi-minh",
        "title": "Chuyên viên Kiểm toán Nội bộ",
        "job_type": "FULL_TIME",
        "salary_min": 20_000_000,
        "salary_max": 32_000_000,
        "quantity": 2,
        "deadline_days": 52,
        "offset_hours": 34,
        "description": (
            "Đánh giá hệ thống kiểm soát nội bộ, quy trình vận hành và tính tuân thủ tài chính tại các "
            "đơn vị thành viên và khách hàng tư vấn. Lập báo cáo phát hiện rủi ro, đề xuất giải pháp "
            "khắc phục và theo dõi thực hiện sau kiểm toán."
        ),
        "benefits": (
            "Thu nhập cạnh tranh, thưởng hiệu quả dự án; tài trợ thi chứng chỉ CIA/ACCA; "
            "gói bảo hiểm sức khỏe cao cấp."
        ),
        "positions": [
            ("Internal Auditor", 2),
        ],
        "requirements": [
            ("EXPERIENCE", "Từ 2 năm kinh nghiệm kiểm toán độc lập hoặc kiểm toán nội bộ", True),
            ("DEGREE", "Tốt nghiệp Đại học chuyên ngành Kiểm toán, Kế toán, Tài chính", True),
            ("LANGUAGE", "Tiếng Anh đọc hiểu báo cáo tài chính và giao tiếp công việc khá", True),
            ("OTHER", "Ưu tiên ứng viên có chứng chỉ ACCA, CPA hoặc CIA", False),
        ],
    },
    # 5. Nhân sự / Hành chính (2 tin)
    {
        "company_email": "hr@minhphat.vn",
        "category_slug": "nhan-su-hanh-chinh",
        "location_slug": "da-nang",
        "title": "Chuyên viên Tuyển dụng Nhân sự (Talent Acquisition)",
        "job_type": "FULL_TIME",
        "salary_min": 12_000_000,
        "salary_max": 18_000_000,
        "quantity": 2,
        "deadline_days": 44,
        "offset_hours": 38,
        "description": (
            "Tiếp nhận nhu cầu tuyển dụng từ các phòng ban, đăng tin và chủ động tìm kiếm ứng viên "
            "trên các kênh tuyển dụng. Sàng lọc hồ sơ, sắp xếp phỏng vấn, đánh giá năng lực ứng viên "
            "và hỗ trợ thủ tục tiếp nhận nhân sự mới (onboarding)."
        ),
        "benefits": (
            "Lương cố định + thưởng theo số lượng tuyển dụng thành công; "
            "lộ trình phát triển lên Trưởng nhóm Tuyển dụng; môi trường thân thiện."
        ),
        "positions": [
            ("Talent Acquisition Specialist", 2),
        ],
        "requirements": [
            ("EXPERIENCE", "Từ 1 năm kinh nghiệm tuyển dụng khối văn phòng hoặc kinh doanh", True),
            ("SKILL", "Kỹ năng phỏng vấn đánh giá ứng viên, employer branding và quản lý nguồn ứng viên", True),
            ("DEGREE", "Tốt nghiệp Đại học ngành Quản trị Nhân lực, Kinh tế hoặc liên quan", False),
        ],
    },
    {
        "company_email": "hr@vietan-audit.vn",
        "category_slug": "nhan-su-hanh-chinh",
        "location_slug": "ha-noi",
        "title": "Nhân viên Hành chính - Nhân sự (C&B)",
        "job_type": "FULL_TIME",
        "salary_min": 11_000_000,
        "salary_max": 16_000_000,
        "quantity": 1,
        "deadline_days": 36,
        "offset_hours": 42,
        "description": (
            "Thực hiện chấm công, tính lương, thưởng hàng tháng và giải quyết các chế độ BHXH, BHYT, "
            "thuế TNCN cho cán bộ nhân viên. Quản lý hợp đồng lao động, hồ sơ nhân sự và điều phối "
            "công tác hành chính văn phòng."
        ),
        "benefits": (
            "Làm việc giờ hành chính từ thứ Hai đến thứ Sáu; hưởng đầy đủ chế độ phép năm, "
            "BHXH và thưởng các dịp lễ Tết."
        ),
        "positions": [
            ("Chuyên viên C&B / Hành chính Nhân sự", 1),
        ],
        "requirements": [
            ("EXPERIENCE", "Tối thiểu 1 năm kinh nghiệm làm C&B hoặc Hành chính - Nhân sự tổng hợp", True),
            ("SKILL", "Am hiểu Luật Lao động, BHXH và thành thạo Excel xử lý bảng lương", True),
            ("OTHER", "Cẩn trọng, bảo mật thông tin và khả năng sắp xếp công việc khoa học", True),
        ],
    },
    # 6. Thiết kế / Sáng tạo (3 tin)
    {
        "company_email": "hr@pixelmedia.vn",
        "category_slug": "thiet-ke-sang-tao",
        "location_slug": "tp-ho-chi-minh",
        "title": "UI/UX Designer (Web & Mobile App)",
        "job_type": "FULL_TIME",
        "salary_min": 18_000_000,
        "salary_max": 30_000_000,
        "quantity": 2,
        "deadline_days": 46,
        "offset_hours": 46,
        "description": (
            "Nghiên cứu hành vi người dùng, thiết kế wireframe, user flow và giao diện hoàn chỉnh "
            "cho website và ứng dụng di động trên Figma. Xây dựng và duy trì Design System nhất quán "
            "cùng đội ngũ Product và lập trình viên."
        ),
        "benefits": (
            "MacBook/PC cấu hình cao; tài trợ tài khoản công cụ thiết kế bản quyền; "
            "thưởng dự án và môi trường đề cao tính sáng tạo."
        ),
        "positions": [
            ("Product UI/UX Designer", 2),
        ],
        "requirements": [
            ("SKILL", "Thành thạo Figma (Auto Layout, Components, Prototyping) và tư duy Design System", True),
            ("EXPERIENCE", "Từ 1.5 năm kinh nghiệm thiết kế sản phẩm Web/Mobile thực tế", True),
            ("OTHER", "Có Portfolio thể hiện rõ quy trình giải quyết vấn đề UX và sản phẩm hoàn thiện", True),
        ],
    },
    {
        "company_email": "hr@pixelmedia.vn",
        "category_slug": "thiet-ke-sang-tao",
        "location_slug": "da-nang",
        "title": "Nhân viên Thiết kế Đồ họa (Graphic Designer)",
        "job_type": "FULL_TIME",
        "salary_min": 10_000_000,
        "salary_max": 16_000_000,
        "quantity": 2,
        "deadline_days": 39,
        "offset_hours": 50,
        "description": (
            "Thiết kế ấn phẩm truyền thông số (banner, social post, landing visual), bộ nhận diện "
            "thương hiệu và tài liệu in ấn (brochure, standee, bao bì) cho các chiến dịch Marketing."
        ),
        "benefits": (
            "Chế độ BHXH đầy đủ; phụ cấp gửi xe, ăn trưa; nghỉ chiều thứ Bảy và Chủ nhật."
        ),
        "positions": [
            ("Graphic Designer", 2),
        ],
        "requirements": [
            ("SKILL", "Sử dụng thành thạo Adobe Photoshop, Illustrator; biết InDesign là lợi thế", True),
            ("EXPERIENCE", "Ít nhất 1 năm kinh nghiệm thiết kế đồ họa 2D/branding", True),
            ("OTHER", "Gu thẩm mỹ hiện đại, bắt kịp xu hướng thị giác và gửi kèm Portfolio", True),
        ],
    },
    {
        "company_email": "hr@pixelmedia.vn",
        "category_slug": "thiet-ke-sang-tao",
        "location_slug": "remote",
        "title": "Video Editor & Motion Graphic",
        "job_type": "CONTRACT",
        "salary_min": 12_000_000,
        "salary_max": 20_000_000,
        "quantity": 1,
        "deadline_days": 58,
        "offset_hours": 54,
        "description": (
            "Dựng video quảng cáo, video giới thiệu sản phẩm, clip ngắn TikTok/Reels và thiết kế "
            "hiệu ứng chuyển động 2D Motion Graphic theo kịch bản từ đội ngũ sáng tạo."
        ),
        "benefits": (
            "Làm việc từ xa linh hoạt thời gian; thanh toán đúng hạn theo hợp đồng; "
            "thưởng thêm cho video đạt hiệu quả cao."
        ),
        "positions": [
            ("Video Editor & Motion Designer", 1),
        ],
        "requirements": [
            ("SKILL", "Thành thạo Adobe Premiere Pro, After Effects và xử lý âm thanh cơ bản", True),
            ("EXPERIENCE", "Có sản phẩm dựng video/motion graphic thực tế trong portfolio", True),
            ("OTHER", "Tư duy nhịp điệu tốt, chủ động giao tiếp tiến độ online", False),
        ],
    },
    # 7. Giáo dục / Đào tạo (2 tin)
    {
        "company_email": "hr@edubright.vn",
        "category_slug": "giao-duc-dao-tao",
        "location_slug": "ha-noi",
        "title": "Giảng viên Tiếng Anh Giao tiếp & IELTS",
        "job_type": "PART_TIME",
        "salary_min": 15_000_000,
        "salary_max": 30_000_000,
        "quantity": 3,
        "deadline_days": 45,
        "offset_hours": 58,
        "description": (
            "Giảng dạy các lớp Tiếng Anh Giao tiếp và luyện thi IELTS theo giáo trình chuẩn của trung tâm. "
            "Theo dõi tiến độ học tập, chấm chữa bài tập và tư vấn lộ trình cải thiện kỹ năng cho học viên."
        ),
        "benefits": (
            "Thù lao giảng dạy hấp dẫn theo giờ + thưởng kết quả đầu ra học viên; "
            "lịch dạy linh hoạt các ca tối hoặc cuối tuần; cung cấp đầy đủ học liệu."
        ),
        "positions": [
            ("Giảng viên IELTS", 2),
            ("Giảng viên Tiếng Anh Giao tiếp", 1),
        ],
        "requirements": [
            ("DEGREE", "Sở hữu chứng chỉ IELTS 7.5+ (hoặc tương đương) và bằng Sư phạm/Ngôn ngữ Anh/TESOL", True),
            ("EXPERIENCE", "Có tối thiểu 1 năm kinh nghiệm giảng dạy Tiếng Anh hoặc luyện thi IELTS", True),
            ("SKILL", "Kỹ năng truyền đạt cuốn hút, tạo động lực và quản lý lớp học hiệu quả", True),
        ],
    },
    {
        "company_email": "hr@edubright.vn",
        "category_slug": "giao-duc-dao-tao",
        "location_slug": "tp-ho-chi-minh",
        "title": "Chuyên viên Đào tạo Nội bộ (L&D)",
        "job_type": "FULL_TIME",
        "salary_min": 14_000_000,
        "salary_max": 22_000_000,
        "quantity": 1,
        "deadline_days": 49,
        "offset_hours": 62,
        "description": (
            "Khảo sát nhu cầu đào tạo, xây dựng kế hoạch và thiết kế bài giảng e-learning hoặc trực tiếp "
            "cho đội ngũ nhân sự và giáo viên. Tổ chức các chương trình hội nhập, đào tạo kỹ năng mềm "
            "và đánh giá hiệu quả sau đào tạo."
        ),
        "benefits": (
            "Môi trường giáo dục chuyên nghiệp; hỗ trợ học bổng khóa học cho nhân viên và người thân; "
            "BHXH đầy đủ và lương tháng 13."
        ),
        "positions": [
            ("Learning & Development Specialist", 1),
        ],
        "requirements": [
            ("EXPERIENCE", "Từ 1.5 năm kinh nghiệm trong lĩnh vực Đào tạo (L&D) hoặc Phát triển nhân lực", True),
            ("SKILL", "Kỹ năng đứng lớp, thiết kế slide/e-learning và đánh giá khung năng lực", True),
            ("LANGUAGE", "Tiếng Anh giao tiếp và đọc tài liệu đào tạo tốt", False),
        ],
    },
    # 8. Sản xuất / Kỹ thuật (2 tin)
    {
        "company_email": "hr@daiviet-tech.vn",
        "category_slug": "san-xuat-ky-thuat",
        "location_slug": "binh-duong",
        "title": "Kỹ sư Tự động hóa & Điều khiển (PLC)",
        "job_type": "FULL_TIME",
        "salary_min": 18_000_000,
        "salary_max": 28_000_000,
        "quantity": 2,
        "deadline_days": 54,
        "offset_hours": 66,
        "description": (
            "Thiết kế sơ đồ điện điều khiển, lập trình PLC (Siemens, Mitsubishi), màn hình HMI/SCADA "
            "và chạy thử nghiệm các dây chuyền tự động hóa tại nhà máy khách hàng. Phối hợp bảo trì "
            "và xử lý sự cố kỹ thuật trong quá trình vận hành."
        ),
        "benefits": (
            "Phụ cấp công trình và xe đưa đón; BHXH đầy đủ + bảo hiểm tai nạn 24/7; "
            "thưởng hoàn thành dự án và tăng lương theo năng lực."
        ),
        "positions": [
            ("Kỹ sư Lập trình PLC / Tự động hóa", 2),
        ],
        "requirements": [
            ("DEGREE", "Tốt nghiệp Đại học chuyên ngành Tự động hóa, Cơ điện tử hoặc Kỹ thuật Điện", True),
            ("EXPERIENCE", "Từ 2 năm kinh nghiệm lập trình PLC Siemens/Mitsubishi và thiết kế tủ điện", True),
            ("SKILL", "Đọc hiểu bản vẽ kỹ thuật AutoCAD Electrical và giao tiếp với hệ thống cảm biến công nghiệp", True),
        ],
    },
    {
        "company_email": "hr@daiviet-tech.vn",
        "category_slug": "san-xuat-ky-thuat",
        "location_slug": "hai-phong",
        "title": "Kỹ sư Quản lý Chất lượng Sản xuất (QA/QC)",
        "job_type": "FULL_TIME",
        "salary_min": 14_000_000,
        "salary_max": 22_000_000,
        "quantity": 2,
        "deadline_days": 47,
        "offset_hours": 70,
        "description": (
            "Xây dựng tiêu chuẩn kiểm tra chất lượng đầu vào (IQC), trong quá trình sản xuất (PQC) "
            "và thành phẩm (OQC). Phân tích nguyên nhân lỗi bằng công cụ QC, lập báo cáo 8D và duy trì "
            "hệ thống quản lý chất lượng ISO 9001."
        ),
        "benefits": (
            "Hỗ trợ suất ăn ca tại nhà máy; phụ cấp chuyên cần và đi lại; "
            "được đào tạo chuyên sâu về tiêu chuẩn ISO và Six Sigma."
        ),
        "positions": [
            ("Kỹ sư QA/QC Sản xuất", 2),
        ],
        "requirements": [
            ("DEGREE", "Tốt nghiệp Cao đẳng/Đại học ngành Cơ khí, Kỹ thuật Công nghiệp hoặc tương đương", True),
            ("EXPERIENCE", "Tối thiểu 1.5 năm kinh nghiệm QA/QC tại nhà máy sản xuất", True),
            ("SKILL", "Am hiểu ISO 9001, sử dụng thành thạo dụng cụ đo kiểm cơ khí và 7 công cụ QC", True),
        ],
    },
    # 9. Y tế / Dược (2 tin)
    {
        "company_email": "hr@tamanpharma.vn",
        "category_slug": "y-te-duoc",
        "location_slug": "tp-ho-chi-minh",
        "title": "Trình Dược viên ETC / OTC",
        "job_type": "FULL_TIME",
        "salary_min": 15_000_000,
        "salary_max": 26_000_000,
        "quantity": 4,
        "deadline_days": 41,
        "offset_hours": 74,
        "description": (
            "Giới thiệu thông tin sản phẩm dược phẩm và thực phẩm bảo vệ sức khỏe đến các nhà thuốc, "
            "phòng khám và bệnh viện trên địa bàn phụ trách. Chăm sóc khách hàng định kỳ, tiếp nhận "
            "đơn hàng và phối hợp triển khai chương trình hội thảo chuyên môn."
        ),
        "benefits": (
            "Lương cơ bản + thưởng doanh số tháng/quý hấp dẫn; phụ cấp xăng xe, điện thoại; "
            "được đào tạo kiến thức sản phẩm bài bản bởi đội ngũ Dược sĩ."
        ),
        "positions": [
            ("Trình Dược viên OTC", 2),
            ("Trình Dược viên ETC", 2),
        ],
        "requirements": [
            ("DEGREE", "Tốt nghiệp Trung cấp/Cao đẳng/Đại học ngành Y, Dược hoặc Kinh tế có kinh nghiệm ngành Dược", True),
            ("EXPERIENCE", "Ưu tiên ứng viên có từ 1 năm kinh nghiệm trình dược viên địa bàn", False),
            ("SKILL", "Kỹ năng giao tiếp khéo léo, trung thực và chịu được áp lực doanh số", True),
        ],
    },
    {
        "company_email": "hr@tamanpharma.vn",
        "category_slug": "y-te-duoc",
        "location_slug": "can-tho",
        "title": "Dược sĩ Nhà thuốc & Tư vấn Chuyên môn",
        "job_type": "FULL_TIME",
        "salary_min": 10_000_000,
        "salary_max": 16_000_000,
        "quantity": 3,
        "deadline_days": 43,
        "offset_hours": 78,
        "description": (
            "Tư vấn sử dụng thuốc an toàn, hợp lý theo đơn và không kê đơn cho khách hàng tại hệ thống "
            "nhà thuốc chuẩn GPP. Kiểm tra hạn dùng, bảo quản thuốc đúng quy định và cập nhật dữ liệu "
            "bán hàng trên phần mềm quản lý nhà thuốc."
        ),
        "benefits": (
            "Lương cứng + thưởng doanh số nhà thuốc; hỗ trợ chỗ ở hoặc phụ cấp đi lại; "
            "tham gia đầy đủ BHXH và đào tạo cập nhật kiến thức dược lâm sàng."
        ),
        "positions": [
            ("Dược sĩ Tư vấn Nhà thuốc", 3),
        ],
        "requirements": [
            ("DEGREE", "Tốt nghiệp Cao đẳng hoặc Đại học Dược", True),
            ("SKILL", "Nắm vững kiến thức dược lý, cắt liều tư vấn và quy chuẩn thực hành tốt nhà thuốc GPP", True),
            ("OTHER", "Tận tâm, giao tiếp nhẹ nhàng và tinh thần phục vụ khách hàng tốt", True),
        ],
    },
    # 10. Khác (2 tin)
    {
        "company_email": "hr@namphuong-logistics.vn",
        "category_slug": "khac",
        "location_slug": "dong-nai",
        "title": "Nhân viên Điều phối Logistics & Xuất nhập khẩu",
        "job_type": "FULL_TIME",
        "salary_min": 12_000_000,
        "salary_max": 19_000_000,
        "quantity": 2,
        "deadline_days": 51,
        "offset_hours": 82,
        "description": (
            "Theo dõi lịch trình vận chuyển container nội địa và quốc tế, kiểm tra bộ chứng từ xuất nhập khẩu "
            "(Invoice, Packing List, B/L, C/O) và phối hợp khai báo hải quan điện tử. Xử lý các tình huống "
            "phát sinh tại cảng/kho nhằm đảm bảo giao hàng đúng tiến độ."
        ),
        "benefits": (
            "Phụ cấp ăn trưa và điện thoại; thưởng hiệu suất cuối năm; "
            "đầy đủ chế độ BHXH và cơ hội thăng tiến lên Điều phối trưởng."
        ),
        "positions": [
            ("Logistics & XNK Coordinator", 2),
        ],
        "requirements": [
            ("DEGREE", "Tốt nghiệp Cao đẳng/Đại học chuyên ngành Logistics, Kinh doanh quốc tế hoặc Ngoại thương", True),
            ("EXPERIENCE", "Từ 1 năm kinh nghiệm chứng từ XNK hoặc điều phối vận tải", True),
            ("LANGUAGE", "Tiếng Anh đọc hiểu chứng từ thương mại và giao tiếp email tốt", True),
        ],
    },
    {
        "company_email": "hr@namphuong-logistics.vn",
        "category_slug": "khac",
        "location_slug": "hue",
        "title": "Chuyên viên Chăm sóc Khách hàng (Customer Success)",
        "job_type": "FULL_TIME",
        "salary_min": 9_000_000,
        "salary_max": 14_000_000,
        "quantity": 2,
        "deadline_days": 37,
        "offset_hours": 86,
        "description": (
            "Tiếp nhận và giải đáp yêu cầu của khách hàng sử dụng dịch vụ qua tổng đài, email và live chat. "
            "Theo dõi chất lượng đơn hàng dịch vụ, xử lý khiếu nại kịp thời và ghi nhận phản hồi để "
            "phối hợp các bộ phận nội bộ cải thiện trải nghiệm khách hàng."
        ),
        "benefits": (
            "Môi trường làm việc chuyên nghiệp, điều hòa thoáng mát; thưởng KPI hài lòng khách hàng; "
            "đầy đủ BHXH và nghỉ phép năm."
        ),
        "positions": [
            ("Customer Success Executive", 2),
        ],
        "requirements": [
            ("EXPERIENCE", "Ưu tiên ứng viên có từ 6 tháng kinh nghiệm CSKH hoặc hỗ trợ dịch vụ", False),
            ("SKILL", "Kỹ năng lắng nghe, xử lý tình huống khéo léo và đánh máy nhanh", True),
            ("OTHER", "Kiên nhẫn, thái độ tích cực và sẵn sàng hỗ trợ khách hàng", True),
        ],
    },
]


def seed() -> None:
    try:
        with engine.connect():
            pass
    except SQLAlchemyError as exc:
        sys.exit(
            f"Không kết nối được MySQL: {exc}\n"
            "-> Hãy bật MySQL trong XAMPP và kiểm tra cấu hình trong BackEnd/.env."
        )

    db = SessionLocal()
    try:
        recruiter_role = db.scalar(select(Role).where(Role.code == RECRUITER))
        admin_role = db.scalar(select(Role).where(Role.code == ADMIN))
        if recruiter_role is None:
            sys.exit("Thiếu role RECRUITER trong bảng roles. Hãy chạy db/setup_db.py trước.")

        admin_user = None
        if admin_role is not None:
            admin_user = db.scalar(
                select(User).where(User.role_id == admin_role.id).order_by(User.id.asc())
            )
        reviewer_id = admin_user.id if admin_user else None

        categories_by_slug = {c.slug: c for c in db.scalars(select(Category)).all()}
        locations_by_slug = {loc.slug: loc for loc in db.scalars(select(Location)).all()}

        missing_cats = {
            item["category_slug"]
            for item in SEED_JOBS
            if item["category_slug"] not in categories_by_slug
        }
        missing_locs = {
            item["location_slug"]
            for item in SEED_JOBS
            if item["location_slug"] not in locations_by_slug
        }
        if missing_cats:
            sys.exit(f"Thiếu ngành nghề trong bảng categories: {', '.join(sorted(missing_cats))}")
        if missing_locs:
            sys.exit(f"Thiếu địa điểm trong bảng locations: {', '.join(sorted(missing_locs))}")

        now = datetime.now()
        default_pw_hash = hash_password("Recruiter@123")

        companies_by_email: dict[str, Company] = {}
        created_companies = 0

        for item in SEED_RECRUITERS:
            email = item["email"]
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                user = User(
                    role_id=recruiter_role.id,
                    email=email,
                    password_hash=default_pw_hash,
                    full_name=item["full_name"],
                    is_active=True,
                    email_verified_at=now,
                )
                db.add(user)
                db.flush()

            company = db.scalar(select(Company).where(Company.owner_id == user.id))
            if company is None:
                comp_data = item["company"]
                company = Company(
                    owner_id=user.id,
                    name=comp_data["name"],
                    address=comp_data["address"],
                    website=comp_data["website"],
                    description=comp_data["description"],
                )
                db.add(company)
                db.flush()
                created_companies += 1

            companies_by_email[email] = company

        created_jobs = 0
        skipped_jobs = 0
        today = date.today()

        for item in SEED_JOBS:
            company = companies_by_email[item["company_email"]]
            existing = db.scalar(
                select(Job).where(Job.company_id == company.id, Job.title == item["title"])
            )
            if existing is not None:
                skipped_jobs += 1
                continue

            category = categories_by_slug[item["category_slug"]]
            location = locations_by_slug[item["location_slug"]]
            published_at = now - timedelta(hours=item["offset_hours"])

            job = Job(
                company_id=company.id,
                category_id=category.id,
                location_id=location.id,
                title=item["title"],
                description=item["description"],
                benefits=item["benefits"],
                salary_min=item["salary_min"],
                salary_max=item["salary_max"],
                job_type=item["job_type"],
                quantity=item["quantity"],
                deadline=today + timedelta(days=item["deadline_days"]),
                status="APPROVED",
                published_at=published_at,
            )
            db.add(job)
            db.flush()

            for idx, (pos_title, pos_qty) in enumerate(item["positions"]):
                db.add(
                    JobPosition(
                        job_id=job.id,
                        title=pos_title,
                        quantity=pos_qty,
                        sort_order=idx,
                    )
                )

            for idx, (req_type, req_content, req_mandatory) in enumerate(item["requirements"]):
                db.add(
                    JobRequirement(
                        job_id=job.id,
                        type=req_type,
                        content=req_content,
                        is_required=req_mandatory,
                        sort_order=idx,
                    )
                )

            db.add(
                JobModeration(
                    job_id=job.id,
                    reviewer_id=reviewer_id,
                    status="APPROVED",
                    reviewed_at=published_at,
                )
            )
            created_jobs += 1

        db.commit()
        print(
            f"Hoàn tất nạp dữ liệu mẫu: +{created_companies} công ty mới, "
            f"+{created_jobs} tin tuyển dụng mới (bỏ qua {skipped_jobs} tin đã tồn tại)."
        )
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
