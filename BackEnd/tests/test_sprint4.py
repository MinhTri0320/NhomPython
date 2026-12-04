"""Unit test cho Sprint 4: Thông báo, Cảnh báo, Thống kê, Xuất báo cáo & Quản trị Admin."""
from datetime import date, datetime, timedelta
import io
import unittest
import zipfile

from pydantic import ValidationError
from sqlalchemy import BigInteger, create_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker


@compiles(BigInteger, "sqlite")
def _bi_as_int_sqlite(type_, compiler, **kw):
    return "INTEGER"

import models  # noqa: F401
from config.database import Base
from models.application import Application
from models.catalog import Category, Location
from models.company import Company
from models.job import Job
from models.notification import Notification
from models.role import ADMIN, CANDIDATE, RECRUITER, Role
from models.token import RefreshToken
from models.user import User
from schemas.sprint4 import (
    AdminJobStatusIn,
    AdminUserRoleIn,
    CatalogItemIn,
    JobReportCreateIn,
    JobReportHandleIn,
)
from services import adminService, exportService, jobService, notificationService, statsService
from services.errors import AppError


class Sprint4SchemaAndExportTest(unittest.TestCase):
    def test_slugify_tieng_viet(self):
        self.assertEqual(adminService.slugify("Công nghệ thông tin"), "cong-nghe-thong-tin")
        self.assertEqual(adminService.slugify("Đà Nẵng"), "da-nang")
        self.assertEqual(adminService.slugify("  TP. Hồ Chí Minh  "), "tp-ho-chi-minh")

    def test_catalog_item_in_validation(self):
        item = CatalogItemIn(name="  Kỹ thuật phần mềm  ")
        self.assertEqual(item.name, "Kỹ thuật phần mềm")
        self.assertTrue(item.is_active)
        with self.assertRaises(ValidationError):
            CatalogItemIn(name="A")

    def test_job_report_create_in_validation(self):
        rep = JobReportCreateIn(reason="  Tin tuyển dụng lừa đảo  ")
        self.assertEqual(rep.reason, "Tin tuyển dụng lừa đảo")
        with self.assertRaises(ValidationError):
            JobReportCreateIn(reason="abc")

    def test_admin_user_role_in_validation(self):
        self.assertEqual(AdminUserRoleIn(role="RECRUITER").role, "RECRUITER")
        with self.assertRaises(ValidationError):
            AdminUserRoleIn(role="SUPERUSER")

    def test_job_report_handle_in_validation(self):
        h = JobReportHandleIn(status="RESOLVED", job_action="HIDE_JOB", note="Vi phạm")
        self.assertEqual(h.job_action, "HIDE_JOB")
        with self.assertRaises(ValidationError):
            JobReportHandleIn(status="OPEN")

    def test_admin_job_status_in_validation(self):
        self.assertEqual(AdminJobStatusIn(status="HIDDEN").status, "HIDDEN")
        with self.assertRaises(ValidationError):
            AdminJobStatusIn(status="REJECTED", reason="   ")

    def test_build_xlsx_bytes_hop_le(self):
        data = exportService.build_xlsx_bytes([
            ("Thong ke", ["Ngành nghề", "Số lượng"], [["Công nghệ thông tin", 12]]),
        ])
        self.assertTrue(data.startswith(b"PK"))
        with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
            names = zf.namelist()
            self.assertIn("xl/workbook.xml", names)
            self.assertIn("xl/worksheets/sheet1.xml", names)
            sheet_xml = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
            self.assertIn("Công nghệ thông tin", sheet_xml)

    def test_build_pdf_bytes_hop_le(self):
        pdf_bytes = exportService.build_pdf_bytes(
            "BAO CAO TEST",
            "Ngay: 04/12/2026",
            [("Tong quan", ["Chi so", "Gia tri"], [["Tong tin", 5]])],
        )
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertIn(b"%%EOF", pdf_bytes)


class Sprint4ServiceIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=self.engine)
        SessionLocal = sessionmaker(bind=self.engine)
        self.db = SessionLocal()

        r_cand = Role(code=CANDIDATE, name="Ứng viên")
        r_rec = Role(code=RECRUITER, name="Nhà tuyển dụng")
        r_adm = Role(code=ADMIN, name="Quản trị viên")
        self.db.add_all([r_cand, r_rec, r_adm])
        self.db.flush()

        self.admin = User(role_id=r_adm.id, email="admin@test.com", password_hash="x", full_name="Admin", is_active=True)
        self.recruiter = User(role_id=r_rec.id, email="rec@test.com", password_hash="x", full_name="Recruiter", is_active=True)
        self.candidate = User(role_id=r_cand.id, email="cand@test.com", password_hash="x", full_name="Candidate", is_active=True)
        self.db.add_all([self.admin, self.recruiter, self.candidate])
        self.db.flush()

        self.cat = Category(name="CNTT", slug="cntt", is_active=True)
        self.loc = Location(name="Hà Nội", slug="ha-noi", is_active=True)
        self.db.add_all([self.cat, self.loc])
        self.db.flush()

        self.company = Company(owner_id=self.recruiter.id, name="ABC Tech")
        self.db.add(self.company)
        self.db.flush()

        self.job = Job(
            company_id=self.company.id,
            category_id=self.cat.id,
            location_id=self.loc.id,
            title="Python Backend Dev",
            description="Xây dựng API FastAPI",
            deadline=date.today() + timedelta(days=3),
            status="APPROVED",
            view_count=25,
        )
        self.db.add(self.job)
        self.db.flush()

        self.app = Application(
            job_id=self.job.id,
            candidate_id=self.candidate.id,
            cv_snapshot_path="cvs/snap.pdf",
            status="SUBMITTED",
            applied_at=datetime.now() - timedelta(days=5),
        )
        self.db.add(self.app)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_recruiter_alerts_and_notification_center(self):
        created = notificationService.generate_recruiter_alerts(self.db, self.recruiter)
        self.assertEqual(created, 2)  # 1 JOB_EXPIRING + 1 APPLICATION_PENDING

        # Không sinh trùng trong 24h
        created_again = notificationService.generate_recruiter_alerts(self.db, self.recruiter)
        self.assertEqual(created_again, 0)

        items, unread, total = notificationService.list_notifications(self.db, self.recruiter)
        self.assertEqual(total, 2)
        self.assertEqual(unread, 2)

        notificationService.mark_read(self.db, self.recruiter, items[0].id)
        self.assertEqual(notificationService.get_unread_count(self.db, self.recruiter), 1)

        marked = notificationService.mark_all_read(self.db, self.recruiter)
        self.assertEqual(marked, 1)
        self.assertEqual(notificationService.get_unread_count(self.db, self.recruiter), 0)

    def test_notification_search_and_show_all(self):
        base_time = datetime.now() - timedelta(days=10)
        n1 = Notification(
            user_id=self.candidate.id,
            type="APPLICATION_STATUS",
            title="Hồ sơ đã được tiếp nhận",
            content="Công ty ABC đã nhận hồ sơ của bạn.",
            is_read=True,
            created_at=base_time,
        )
        n2 = Notification(
            user_id=self.candidate.id,
            type="APPLICATION_STATUS",
            title="Cập nhật trạng thái hồ sơ",
            content="Bạn được mời phỏng vấn vị trí Python Backend.",
            is_read=False,
            created_at=base_time + timedelta(days=2),
        )
        n3 = Notification(
            user_id=self.candidate.id,
            type="SYSTEM",
            title="Thông báo bảo trì hệ thống",
            content="Hệ thống nâng cấp vào cuối tuần.",
            is_read=False,
            created_at=base_time + timedelta(days=5),
        )
        n4 = Notification(
            user_id=self.candidate.id,
            type="APPLICATION_STATUS",
            title="Lịch phỏng vấn vòng 2",
            content="Vui lòng xác nhận tham gia đúng giờ.",
            is_read=True,
            created_at=base_time + timedelta(days=8),
        )
        self.db.add_all([n1, n2, n3, n4])
        self.db.commit()

        # Giới hạn limit=2 chỉ trả 2 thông báo mới nhất nhưng total vẫn là 4
        items_limited, unread, total = notificationService.list_notifications(self.db, self.candidate, limit=2)
        self.assertEqual(len(items_limited), 2)
        self.assertEqual([i.id for i in items_limited], [n4.id, n3.id])
        self.assertEqual(total, 4)
        self.assertEqual(unread, 2)

        # show_all=True bỏ qua limit, trả đầy đủ từ trước đến nay
        items_all, _, total_all = notificationService.list_notifications(
            self.db, self.candidate, limit=2, show_all=True
        )
        self.assertEqual(len(items_all), 4)
        self.assertEqual([i.id for i in items_all], [n4.id, n3.id, n2.id, n1.id])
        self.assertEqual(total_all, 4)

        # Tìm kiếm theo từ khóa khớp cả tiêu đề (n4) và nội dung (n2)
        items_kw, unread_kw, total_kw = notificationService.list_notifications(
            self.db, self.candidate, keyword="phỏng vấn", show_all=True
        )
        self.assertEqual([i.id for i in items_kw], [n4.id, n2.id])
        self.assertEqual(total_kw, 2)
        self.assertEqual(unread_kw, 2)

        # Kết hợp unread_only=True và keyword
        items_unread_kw, _, total_unread_kw = notificationService.list_notifications(
            self.db, self.candidate, unread_only=True, keyword="phỏng vấn", show_all=True
        )
        self.assertEqual([i.id for i in items_unread_kw], [n2.id])
        self.assertEqual(total_unread_kw, 1)

    def test_recruiter_and_admin_dashboard_and_export(self):
        rec_dash = statsService.get_recruiter_dashboard(self.db, self.recruiter)
        self.assertEqual(rec_dash.total_jobs, 1)
        self.assertEqual(rec_dash.active_jobs, 1)
        self.assertEqual(rec_dash.total_applications, 1)
        self.assertEqual(len(rec_dash.expiring_soon), 1)
        self.assertEqual(len(rec_dash.overdue_applications), 1)

        adm_dash = statsService.get_admin_dashboard(self.db)
        self.assertEqual(adm_dash.total_users, 3)
        self.assertEqual(adm_dash.jobs_approved, 1)
        self.assertEqual(len(adm_dash.category_stats), 1)

        xlsx_bytes, fname, _ = exportService.export_recruiter_report(self.db, self.recruiter, "excel")
        self.assertTrue(fname.endswith(".xlsx"))
        self.assertTrue(xlsx_bytes.startswith(b"PK"))

        pdf_bytes, pdf_name, _ = exportService.export_admin_report(self.db, self.admin, "pdf")
        self.assertTrue(pdf_name.endswith(".pdf"))
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))

    def test_admin_catalog_user_role_and_violation_report(self):
        # Đổi vai trò người dùng
        updated = adminService.change_user_role(self.db, self.admin, self.candidate.id, RECRUITER)
        self.assertEqual(updated.role.code, RECRUITER)
        self.assertEqual(notificationService.get_unread_count(self.db, self.candidate), 1)

        # Quản lý danh mục
        new_cat = adminService.create_category(self.db, CatalogItemIn(name="Trí tuệ nhân tạo"))
        self.assertEqual(new_cat.slug, "tri-tue-nhan-tao")
        adminService.delete_category(self.db, new_cat.id)
        with self.assertRaises(AppError):
            adminService.delete_category(self.db, self.cat.id)  # đang có job

        # Báo cáo vi phạm & xử lý ẩn tin (Admin nhận thông báo mới)
        with self.assertRaises(AppError):
            adminService.create_job_report(
                self.db, self.recruiter, self.job.id, JobReportCreateIn(reason="Tự báo cáo tin mình")
            )

        rep = adminService.create_job_report(
            self.db, self.candidate, self.job.id, JobReportCreateIn(reason="Thông tin lương không đúng thực tế")
        )
        self.assertEqual(rep.status, "OPEN")
        self.assertEqual(notificationService.get_unread_count(self.db, self.admin), 1)

        handled = adminService.handle_report(
            self.db,
            self.admin,
            rep.id,
            JobReportHandleIn(status="RESOLVED", job_action="HIDE_JOB", note="Đã ẩn tin vi phạm"),
        )
        self.assertEqual(handled.status, "RESOLVED")
        self.db.refresh(self.job)
        self.assertEqual(self.job.status, "HIDDEN")

        # Không thể báo cáo tin không ở trạng thái APPROVED
        with self.assertRaises(AppError):
            adminService.create_job_report(
                self.db, self.candidate, self.job.id, JobReportCreateIn(reason="Báo cáo tin đang ẩn")
            )

    def test_token_revocation_direct_job_actions_and_withdrawn_stats(self):
        rt = RefreshToken(
            user_id=self.candidate.id,
            token_hash="a" * 64,
            expires_at=datetime.now() + timedelta(days=7),
        )
        self.db.add(rt)
        self.db.commit()

        # Khóa user phải thu hồi refresh token
        adminService.toggle_user_status(self.db, self.admin, self.candidate.id)
        self.db.refresh(rt)
        self.assertIsNotNone(rt.revoked_at)

        # Đơn WITHDRAWN không tính vào total_applications của NTD
        withdrawn_app = Application(
            job_id=self.job.id,
            candidate_id=self.admin.id,
            cv_snapshot_path="cvs/w.pdf",
            status="WITHDRAWN",
        )
        self.db.add(withdrawn_app)
        self.db.commit()
        dash = statsService.get_recruiter_dashboard(self.db, self.recruiter, trigger_alerts=False)
        self.assertEqual(dash.total_applications, 1)
        self.assertEqual(dash.cnt_withdrawn, 1)

        # Admin trực tiếp đóng và xóa tin
        closed_job = jobService.admin_update_job_status(self.db, self.admin, self.job.id, "CLOSED")
        self.assertEqual(closed_job.status, "CLOSED")
        jobService.admin_delete_job(self.db, self.admin, self.job.id)
        self.assertIsNone(self.db.get(Job, self.job.id))


if __name__ == "__main__":
    unittest.main()
