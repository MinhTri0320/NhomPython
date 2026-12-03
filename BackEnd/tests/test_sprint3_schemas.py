import unittest

from pydantic import ValidationError

from schemas.application import ApplicationCreateIn, ApplicationStatusUpdateIn
from schemas.job import PaginatedJobsOut


class Sprint3SchemaTest(unittest.TestCase):
    def test_tao_don_ung_tuyen_chuan_hoa_cover_letter(self):
        obj = ApplicationCreateIn(job_id=1, cv_id=2, cover_letter="   ")
        self.assertIsNone(obj.cover_letter)

        obj2 = ApplicationCreateIn(job_id=1, cv_id=2, cover_letter="  Xin chào  ")
        self.assertEqual(obj2.cover_letter, "Xin chào")

    def test_cap_nhat_trang_thai_ho_so_hop_le(self):
        ok_interview = ApplicationStatusUpdateIn(status="interview", note="Hẹn 9h sáng mai")
        self.assertEqual(ok_interview.status, "INTERVIEW")
        self.assertEqual(ok_interview.note, "Hẹn 9h sáng mai")

        ok_hired = ApplicationStatusUpdateIn(status="HIRED")
        self.assertEqual(ok_hired.status, "HIRED")

    def test_tu_choi_ho_so_bat_buoc_nhap_ly_do(self):
        with self.assertRaises(ValidationError):
            ApplicationStatusUpdateIn(status="REJECTED", reject_reason="  ")

        ok_reject = ApplicationStatusUpdateIn(status="REJECTED", reject_reason="Chưa đủ kinh nghiệm")
        self.assertEqual(ok_reject.reject_reason, "Chưa đủ kinh nghiệm")

    def test_trang_thai_khong_hop_le_bi_chan(self):
        with self.assertRaises(ValidationError):
            ApplicationStatusUpdateIn(status="SUBMITTED")
        with self.assertRaises(ValidationError):
            ApplicationStatusUpdateIn(status="WITHDRAWN")

    def test_paginated_jobs_out(self):
        page_obj = PaginatedJobsOut(items=[], total=15, page=2, page_size=6, total_pages=3)
        self.assertEqual(page_obj.total_pages, 3)
        self.assertEqual(page_obj.page, 2)


if __name__ == "__main__":
    unittest.main()
