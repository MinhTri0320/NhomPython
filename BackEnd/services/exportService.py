"""Dịch vụ xuất báo cáo Excel (.xlsx) và PDF (.pdf) cho Nhà tuyển dụng & Admin (TRIS-123)."""
from datetime import datetime
import io
import os
import unicodedata
import zipfile
from xml.sax.saxutils import escape as xml_escape

from sqlalchemy.orm import Session

from models.user import User
from services import statsService


def _col_letter(idx: int) -> str:
    """Chuyển chỉ số cột 1-based thành chữ cái Excel (1 -> A, 27 -> AA)."""
    res = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        res = chr(65 + rem) + res
    return res


def build_xlsx_bytes(sheets: list[tuple[str, list[str], list[list[object]]]]) -> bytes:
    """Tạo file .xlsx chuẩn OOXML (UTF-8 đầy đủ tiếng Việt, không phụ thuộc thư viện ngoài)."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        content_types_sheets = "".join(
            f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
            f'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        zf.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/styles.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            f"{content_types_sheets}"
            "</Types>",
        )

        zf.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/>'
            "</Relationships>",
        )

        wb_sheets = "".join(
            f'<sheet name="{xml_escape(name[:31])}" sheetId="{i}" r:id="rId{i}"/>'
            for i, (name, _, _) in enumerate(sheets, start=1)
        )
        zf.writestr(
            "xl/workbook.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f"<sheets>{wb_sheets}</sheets>"
            "</workbook>",
        )

        wb_rels = "".join(
            f'<Relationship Id="rId{i}" '
            f'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{i}.xml"/>'
            for i in range(1, len(sheets) + 1)
        )
        zf.writestr(
            "xl/_rels/workbook.xml.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f"{wb_rels}"
            '<Relationship Id="rId99" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
            'Target="styles.xml"/>'
            "</Relationships>",
        )

        zf.writestr(
            "xl/styles.xml",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<fonts count="2">'
            '<font><sz val="11"/><name val="Calibri"/></font>'
            '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
            '</fonts>'
            '<fills count="3">'
            '<fill><patternFill patternType="none"/></fill>'
            '<fill><patternFill patternType="gray125"/></fill>'
            '<fill><patternFill patternType="solid"><fgColor rgb="FF2563EB"/></patternFill></fill>'
            '</fills>'
            '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
            '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
            '<cellXfs count="2">'
            '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
            '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
            '</cellXfs>'
            "</styleSheet>",
        )

        for idx, (_name, headers, rows) in enumerate(sheets, start=1):
            all_rows = [headers] + rows
            row_xml_parts: list[str] = []
            for r_i, row in enumerate(all_rows, start=1):
                cells_xml: list[str] = []
                style_attr = ' s="1"' if r_i == 1 else ""
                for c_i, val in enumerate(row, start=1):
                    ref = f"{_col_letter(c_i)}{r_i}"
                    if isinstance(val, (int, float)) and not isinstance(val, bool):
                        cells_xml.append(f'<c r="{ref}"{style_attr}><v>{val}</v></c>')
                    else:
                        text = "" if val is None else str(val)
                        cells_xml.append(
                            f'<c r="{ref}" t="inlineStr"{style_attr}>'
                            f"<is><t>{xml_escape(text)}</t></is></c>"
                        )
                row_xml_parts.append(f'<row r="{r_i}">{"".join(cells_xml)}</row>')

            sheet_xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                f'<sheetData>{"".join(row_xml_parts)}</sheetData>'
                "</worksheet>"
            )
            zf.writestr(f"xl/worksheets/sheet{idx}.xml", sheet_xml)

    return buf.getvalue()


def _strip_vi_accents(text: str) -> str:
    """Chuyển tiếng Việt có dấu sang không dấu cho fallback PDF Type1."""
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _find_unicode_font() -> str | None:
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def _compute_col_widths(headers: list[str], rows: list[list[object]], total_w: float) -> list[float]:
    """Tính độ rộng từng cột theo tỷ lệ độ dài nội dung để tránh tràn chữ."""
    n = max(1, len(headers))
    weights: list[float] = []
    for idx in range(n):
        max_len = len(str(headers[idx]))
        for row in rows[:50]:
            if idx < len(row) and row[idx] is not None:
                max_len = max(max_len, min(36, len(str(row[idx]))))
        weights.append(float(max(4, max_len)))
    sum_w = sum(weights) or float(n)
    return [round(total_w * w / sum_w, 2) for w in weights]


def _clip_cell_text(text: object, col_w_mm: float) -> str:
    raw = "" if text is None else str(text)
    max_chars = max(5, int(col_w_mm / 2.1))
    if len(raw) <= max_chars:
        return raw
    return raw[: max_chars - 1] + "…"


def build_pdf_bytes(title: str, subtitle: str, sections: list[tuple[str, list[str], list[list[object]]]]) -> bytes:
    """Tạo file PDF báo cáo (ưu tiên fpdf2 Unicode khổ ngang A4, fallback PDF 1.4 thuần)."""
    try:
        from fpdf import FPDF  # type: ignore

        font_path = _find_unicode_font()
        if font_path:
            pdf = FPDF(orientation="L", unit="mm", format="A4")
            pdf.set_auto_page_break(auto=True, margin=12)
            pdf.set_margins(12, 12, 12)
            pdf.add_page()
            pdf.add_font("UniFont", "", font_path)
            printable_w = pdf.w - pdf.l_margin - pdf.r_margin

            pdf.set_font("UniFont", size=15)
            pdf.cell(0, 9, title, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("UniFont", size=9)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(0, 6, subtitle, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(3)

            for sec_title, headers, rows in sections:
                pdf.set_text_color(15, 23, 42)
                pdf.set_font("UniFont", size=11)
                pdf.cell(0, 8, sec_title, new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("UniFont", size=8)

                col_widths = _compute_col_widths(headers, rows, printable_w)
                pdf.set_fill_color(37, 99, 235)
                pdf.set_text_color(255, 255, 255)
                for h, w in zip(headers, col_widths):
                    pdf.cell(w, 7, _clip_cell_text(h, w), border=1, fill=True)
                pdf.ln()

                pdf.set_text_color(15, 23, 42)
                for row in rows:
                    for val, w in zip(row, col_widths):
                        pdf.cell(w, 6, _clip_cell_text(val, w), border=1)
                    pdf.ln()
                pdf.ln(4)
            return bytes(pdf.output())
    except Exception:
        pass

    # Fallback: Pure-Python PDF 1.4 (không phụ thuộc thư viện ngoài)
    lines: list[str] = [
        _strip_vi_accents(title),
        _strip_vi_accents(subtitle),
        "-" * 75,
    ]
    for sec_title, headers, rows in sections:
        lines.append("")
        lines.append(_strip_vi_accents(sec_title))
        lines.append(" | ".join(_strip_vi_accents(str(h)) for h in headers))
        lines.append("-" * 75)
        for row in rows:
            lines.append(" | ".join(_strip_vi_accents(str(v if v is not None else "")) for v in row))

    pages: list[list[str]] = [lines[i : i + 45] for i in range(0, len(lines), 45)] or [["Empty report"]]
    objects: list[bytes] = []

    # 1: Catalog, 2: Pages, 3: Font
    page_ids = [4 + i * 2 for i in range(len(pages))]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {len(pages)} >>\nendobj\n".encode("ascii"))
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n")

    for i, page_lines in enumerate(pages):
        pid = 4 + i * 2
        cid = pid + 1
        stream_lines = ["BT", "/F1 9 Tf", "40 790 Td", "14 TL"]
        for ln in page_lines:
            stream_lines.append(f"({_pdf_escape(ln[:95])}) Tj T*")
        stream_lines.append("ET")
        stream_bytes = "\n".join(stream_lines).encode("latin-1", errors="replace")

        objects.append(
            f"{pid} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 3 0 R >> >> /Contents {cid} 0 R >>\nendobj\n".encode("ascii")
        )
        objects.append(
            f"{cid} 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )

    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(out)


def export_recruiter_report(db: Session, recruiter: User, fmt: str) -> tuple[bytes, str, str]:
    """Xuất báo cáo tuyển dụng (Excel hoặc PDF) cho Nhà tuyển dụng."""
    data = statsService.get_recruiter_dashboard(db, recruiter, trigger_alerts=False)
    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")

    summary_headers = ["Chỉ số", "Giá trị"]
    summary_rows = [
        ["Tổng số tin tuyển dụng", data.total_jobs],
        ["Tin đang hiển thị (APPROVED)", data.active_jobs],
        ["Tin chờ duyệt (PENDING)", data.pending_jobs],
        ["Tin đã đóng (CLOSED)", data.closed_jobs],
        ["Tổng lượt xem tin", data.total_views],
        ["Tổng hồ sơ ứng tuyển", data.total_applications],
        ["Hồ sơ đã nộp (SUBMITTED)", data.cnt_submitted],
        ["Hồ sơ đã xem (VIEWED)", data.cnt_viewed],
        ["Mời phỏng vấn (INTERVIEW)", data.cnt_interview],
        ["Trúng tuyển (HIRED)", data.cnt_hired],
        ["Từ chối (REJECTED)", data.cnt_rejected],
        ["Tỷ lệ trúng tuyển (%)", data.hired_rate_pct],
    ]

    job_headers = ["ID", "Tiêu đề tin", "Trạng thái", "Hạn nộp", "Lượt xem", "Tổng HS", "Chờ xử lý", "Phỏng vấn", "Trúng tuyển"]
    job_rows = [
        [
            j.job_id,
            j.title,
            j.status,
            str(j.deadline),
            j.view_count,
            j.total_applications,
            j.pending_count,
            j.interview_count,
            j.hired_count,
        ]
        for j in data.job_stats
    ]

    if fmt == "pdf":
        content = build_pdf_bytes(
            "BÁO CÁO TUYỂN DỤNG - NHÀ TUYỂN DỤNG",
            f"Người xuất: {recruiter.full_name} ({recruiter.email}) | Ngày: {now_str}",
            [
                ("1. Tổng quan hiệu quả tuyển dụng", summary_headers, summary_rows),
                ("2. Chi tiết theo tin tuyển dụng", job_headers, job_rows),
            ],
        )
        return content, "bao_cao_tuyen_dung.pdf", "application/pdf"

    content = build_xlsx_bytes([
        ("Tong quan", summary_headers, summary_rows),
        ("Chi tiet tin", job_headers, job_rows),
    ])
    return (
        content,
        "bao_cao_tuyen_dung.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


def export_admin_report(db: Session, admin: User, fmt: str) -> tuple[bytes, str, str]:
    """Xuất báo cáo tổng quan hệ thống (Excel hoặc PDF) cho Admin."""
    data = statsService.get_admin_dashboard(db)
    now_str = datetime.now().strftime("%d/%m/%Y %H:%M")

    overview_headers = ["Chỉ số hệ thống", "Số lượng"]
    overview_rows = [
        ["Tổng người dùng", data.total_users],
        ["Ứng viên (CANDIDATE)", data.total_candidates],
        ["Nhà tuyển dụng (RECRUITER)", data.total_recruiters],
        ["Quản trị viên (ADMIN)", data.total_admins],
        ["Tài khoản hoạt động", data.active_users],
        ["Tài khoản bị khóa", data.locked_users],
        ["Tổng tin tuyển dụng", data.total_jobs],
        ["Tin chờ duyệt", data.jobs_pending],
        ["Tin đang hiển thị", data.jobs_approved],
        ["Tổng hồ sơ ứng tuyển", data.total_applications],
        ["Tổng trúng tuyển", data.app_hired],
        ["Báo cáo vi phạm đang mở", data.open_reports],
    ]

    cat_headers = ["ID", "Ngành nghề", "Tổng tin", "Tin hiển thị", "Tổng hồ sơ", "Trúng tuyển"]
    cat_rows = [
        [c.category_id, c.category_name, c.total_jobs, c.active_jobs, c.total_applications, c.total_hired]
        for c in data.category_stats
    ]

    if fmt == "pdf":
        content = build_pdf_bytes(
            "BÁO CÁO THỐNG KÊ TOÀN HỆ THỐNG - ADMIN",
            f"Người xuất: {admin.full_name} ({admin.email}) | Ngày: {now_str}",
            [
                ("1. Tổng quan hệ thống", overview_headers, overview_rows),
                ("2. Thống kê theo ngành nghề", cat_headers, cat_rows),
            ],
        )
        return content, "bao_cao_he_thong_admin.pdf", "application/pdf"

    content = build_xlsx_bytes([
        ("Tong quan he thong", overview_headers, overview_rows),
        ("Theo nganh nghe", cat_headers, cat_rows),
    ])
    return (
        content,
        "bao_cao_he_thong_admin.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
