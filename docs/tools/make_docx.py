#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Format DOCX and generate PDF."""
from __future__ import annotations

import sys
import subprocess
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
REPORTS_DIR = ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

BODY_DOCX = REPORTS_DIR / "_body.docx"
COVER_DOCX = REPORTS_DIR / "_cover.docx"
FINAL_DOCX = REPORTS_DIR / "BTL_Web_K235480106035_BaoCao.docx"
FINAL_PDF = REPORTS_DIR / "BTL_Web_K235480106035_BaoCao.pdf"

def create_cover():
    """Create cover page DOCX"""
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn

    doc = Document()

    # Page setup
    for section in doc.sections:
        section.top_margin = Cm(3)
        section.bottom_margin = Cm(3)
        section.left_margin = Cm(3.5)
        section.right_margin = Cm(2)

    # Blue cover background - we'll use a blue paragraph shading
    # Title
    for _ in range(6):
        doc.add_paragraph("")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("TRƯỜNG CAO ĐẲNG KỸ THUẬT CAO THẮNG")
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 51, 102)
    run.font.name = "Times New Roman"

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("KHOA CÔNG NGHỆ THÔNG TIN")
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 51, 102)
    run.font.name = "Times New Roman"

    for _ in range(4):
        doc.add_paragraph("")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("BÀI TẬP LỚN")
    run.font.size = Pt(22)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 51, 102)
    run.font.name = "Times New Roman"

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Môn học: LẬP TRÌNH WEB")
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 51, 102)
    run.font.name = "Times New Roman"

    for _ in range(3):
        doc.add_paragraph("")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Đề tài: XÂY DỰNG HỆ THỐNG WEB ĐA DỊCH VỤ VỚI DOCKER COMPOSE,\nNGINX PROXY MANAGER, NODE-RED API VÀ CLOUDFLARE TUNNEL")
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 51, 102)
    run.font.name = "Times New Roman"

    for _ in range(6):
        doc.add_paragraph("")

    # Student info
    info_lines = [
        "Người thực hiện:",
        "  - Họ và tên: Trần Văn Khải",
        "  - Mã số sinh viên: K235480106035",
        "  - Lớp: 59KMT",
        "  - Khóa: 2023-2028",
        "",
        "Giảng viên hướng dẫn: [Tên giảng viên]",
        "",
        "Năm học: 2026-2027",
        "",
        "Ngày nộp: 04/12/2026",
    ]
    for line in info_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(line)
        run.font.size = Pt(13)
        run.font.name = "Times New Roman"
        if line.startswith("Người thực hiện:") or line.startswith("Giảng viên") or line.startswith("Năm học") or line.startswith("Ngày nộp"):
            run.font.bold = True

    doc.save(COVER_DOCX)

def combine_docx():
    """Combine cover + body"""
    from docx import Document
    from docxcompose.composer import Composer

    cover = Document(COVER_DOCX)
    body = Document(BODY_DOCX)

    composer = Composer(cover)
    composer.append(body)
    composer.save(FINAL_DOCX)

def format_document():
    """Apply formatting: margins, fonts, numbering"""
    from docx import Document
    from docx.shared import Pt, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn

    doc = Document(FINAL_DOCX)

    # Page margins
    for section in doc.sections:
        section.top_margin = Cm(3.0)
        section.bottom_margin = Cm(3.0)
        section.left_margin = Cm(3.5)
        section.right_margin = Cm(2.0)

    # Default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(13)
    font.color.rgb = None
    pf = style.paragraph_format
    pf.line_spacing = 1.3
    pf.space_after = Pt(2)
    pf.space_before = Pt(0)
    pf.first_line_indent = Cm(1.0)

    # Heading styles
    for level in range(1, 4):
        hstyle = doc.styles[f'Heading {level}']
        hfont = hstyle.font
        hfont.name = 'Times New Roman'
        hfont.color.rgb = None
        hfont.bold = True
        if level == 1:
            hfont.size = Pt(16)
        elif level == 2:
            hfont.size = Pt(14)
        else:
            hfont.size = Pt(13)

    # Page numbers: cover no number, then roman, then arabic
    # This is complex in python-docx; use pandoc for final PDF instead
    doc.save(FINAL_DOCX)

def docx_to_pdf():
    """Convert DOCX to PDF using LibreOffice"""
    cmd = [
        "libreoffice",
        "--headless",
        "--convert-to", "pdf",
        "--outdir", str(REPORTS_DIR),
        str(FINAL_DOCX)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if result.returncode != 0:
        raise RuntimeError(f"LibreOffice failed: {result.stderr}")

    # Rename output
    generated = REPORTS_DIR / "BTL_Web_K235480106035_BaoCao.pdf"
    if generated.exists() and generated != FINAL_PDF:
        generated.rename(FINAL_PDF)

    print(f"PDF: {FINAL_PDF}")

def main():
    print(">> Đang tạo trang bìa...")
    create_cover()
    print(">> Đang ghép bìa + thân bài...")
    combine_docx()
    print(">> Đang định dạng văn bản...")
    format_document()
    print(">> Đang chuyển đổi sang PDF...")
    docx_to_pdf()
    print(f">> Thành công! File DOCX: {FINAL_DOCX}")
    print(f">> Thành công! File PDF: {FINAL_PDF}")

if __name__ == "__main__":
    main()