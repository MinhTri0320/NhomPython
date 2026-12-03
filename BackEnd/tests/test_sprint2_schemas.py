import unittest
from datetime import date

from pydantic import ValidationError

from schemas.candidate import (
    CandidateProfileUpdateIn,
    EducationIn,
    ExperienceIn,
    SkillIn,
)
from schemas.company import CompanyUpdateIn
from schemas.job import (
    JobCreateIn,
    JobModerateIn,
    JobPositionIn,
    JobRequirementIn,
    JobStatusIn,
)


class Sprint2SchemaTest(unittest.TestCase):
    def test_cap_nhat_ho_so_ung_vien(self):
        obj = CandidateProfileUpdateIn(
            full_name="Nguyễn Văn An",
            phone="0987654321",
            gender="male",
            headline="Python Developer",
        )
        self.assertEqual(obj.gender, "MALE")

    def test_gioi_tinh_khong_hop_le(self):
        with self.assertRaises(ValidationError):
            CandidateProfileUpdateIn(gender="UNKNOWN")

    def test_hoc_van_ngay_ket_thuc_nho_hon_bat_dau(self):
        with self.assertRaises(ValidationError):
            EducationIn(
                school="ĐH Bách Khoa",
                start_date=date(2024, 9, 1),
                end_date=date(2023, 6, 1),
            )

    def test_kinh_nghiem_hop_le(self):
        exp = ExperienceIn(
            company="FPT Software",
            position="Backend Intern",
            start_date=date(2025, 1, 1),
            end_date=date(2025, 6, 1),
        )
        self.assertEqual(exp.company, "FPT Software")

    def test_ky_nang_muc_do_chuan_hoa(self):
        s = SkillIn(name="FastAPI", level="advanced")
        self.assertEqual(s.level, "ADVANCED")

        with self.assertRaises(ValidationError):
            SkillIn(name="FastAPI", level="MASTER")

    def test_cong_ty_website_khong_hop_le(self):
        with self.assertRaises(ValidationError):
            CompanyUpdateIn(name="TechVN", website="techvn.com")

        c = CompanyUpdateIn(name="TechVN", website="https://techvn.com")
        self.assertEqual(c.website, "https://techvn.com")

    def test_tin_tuyen_dung_luong_va_so_luong(self):
        with self.assertRaises(ValidationError):
            JobCreateIn(
                title="Python Dev",
                category_id=1,
                location_id=1,
                description="Mô tả công việc",
                salary_min=20000000,
                salary_max=10000000,
                deadline=date(2026, 12, 31),
            )

        with self.assertRaises(ValidationError):
            JobPositionIn(title="Dev", quantity=0)

        req = JobRequirementIn(type="skill", content="Biết Python", is_required=True)
        self.assertEqual(req.type, "SKILL")

    def test_duyet_tin_tu_choi_phai_co_ly_do(self):
        with self.assertRaises(ValidationError):
            JobModerateIn(status="REJECTED", reason="   ")

        ok_approve = JobModerateIn(status="approved")
        self.assertEqual(ok_approve.status, "APPROVED")

        ok_reject = JobModerateIn(status="REJECTED", reason="Thiếu mô tả chi tiết")
        self.assertEqual(ok_reject.reason, "Thiếu mô tả chi tiết")

    def test_trang_thai_tin(self):
        st = JobStatusIn(status="hidden")
        self.assertEqual(st.status, "HIDDEN")


if __name__ == "__main__":
    unittest.main()
