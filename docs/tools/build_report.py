#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build formatted DOCX from markdown chapters using python-docx."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "docs" / "report"
IMAGES_DIR = ROOT / "images"
REPORTS_DIR = ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

CHAPTERS = [
    "01-chuong1.md",
    "02-chuong2.md",
    "03-chuong3.md",
    "04-chuong4.md",
    "05-chuong5.md",
    "06-chuong6.md",
    "07-ket-luan.md",
    "08-tai-lieu-tham-khao.md",
    "09-phu-luc.md",
    "10-tong-ket-va-bai-hoc-kinh-nghiem.md",
]

def read_chapter(name: str) -> str:
    return (REPORT_DIR / name).read_text(encoding="utf-8")

def parse_content(text: str):
    """Parse markdown text into structured elements."""
    elements = []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]

        # Heading
        if line.startswith("# "):
            elements.append(("heading1", line[2:].strip()))
            i += 1
            continue
        if line.startswith("## "):
            elements.append(("heading2", line[3:].strip()))
            i += 1
            continue
        if line.startswith("### "):
            elements.append(("heading3", line[4:].strip()))
            i += 1
            continue

        # Image marker
        img_match = re.match(r"\{\{HINH:\s*([^}]+)\}\}", line)
        if img_match:
            inner = img_match.group(1).strip()
            parts = [p.strip() for p in inner.split("|")]
            path = parts[0]
            caption = parts[1] if len(parts) > 1 else ""
            if path.startswith("images/"):
                path = str(IMAGES_DIR / path[7:])
            elif path.startswith("docs/images/"):
                path = str(ROOT / path)
            elements.append(("image", path, caption))
            i += 1
            continue

        # Table marker
        table_match = re.match(r"\{\{BANG\|([^}]+)\}\}", line)
        if table_match:
            caption = table_match.group(1).strip()
            # Read markdown table
            table_lines = []
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith("|"):
                table_lines.append(lines[j].strip())
                j += 1
            elements.append(("table", caption, table_lines))
            i = j
            continue

        # Code block marker
        if line.strip() == "{{CODE}}":
            code_lines = []
            j = i + 1
            while j < len(lines) and lines[j].strip() != "{{/CODE}}":
                code_lines.append(lines[j])
                j += 1
            elements.append(("code", "\n".join(code_lines)))
            i = j + 1
            continue

        # Horizontal rule
        if line.strip() == "---":
            elements.append(("hr", None))
            i += 1
            continue

        # Regular paragraph
        if line.strip() == "":
            elements.append(("blank", None))
        else:
            elements.append(("para", line))
        i += 1

    return elements

def add_formatted_paragraph(doc, text, style_name="Normal", bold=False, indent=False):
    """Add paragraph with formatting support for bold, italic, inline code."""
    p = doc.add_paragraph(style=style_name)
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.0)

    # Split by markdown formatting
    parts = re.split(r"(\*\*.*?\*\*|\*.*?\*|`.*?`)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = p.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("*") and part.endswith("*") and not part.startswith("**"):
            run = p.add_run(part[1:-1])
            run.italic = True
        elif part.startswith("`") and part.endswith("`"):
            run = p.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(11)
        else:
            run = p.add_run(part)
        run.font.name = "Times New Roman"
        run.font.size = Pt(13)
    return p

def add_image(doc, path, caption):
    """Add image with caption."""
    if not Path(path).exists():
        p = doc.add_paragraph()
        run = p.add_run(f"[Ảnh không tìm thấy: {path}]")
        run.font.color.rgb = RGBColor(255, 0, 0)
        run.font.size = Pt(11)
        return

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(path, width=Inches(6.0))

    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        run.font.size = Pt(12)
        run.font.italic = True
        run.font.name = "Times New Roman"

def add_table(doc, caption, table_lines):
    """Add markdown table."""
    if not table_lines:
        return

    # Parse header
    header = [c.strip() for c in table_lines[0].split("|") if c.strip()]
    # Skip separator line
    rows = []
    for line in table_lines[2:]:
        cells = [c.strip() for c in line.split("|") if c.strip()]
        if cells:
            rows.append(cells)

    if not header:
        return

    table = doc.add_table(rows=1 + len(rows), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Header row
    for i, h in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(10)
                run.font.name = "Times New Roman"

    # Data rows
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            if c_idx < len(header):
                cell = table.rows[r_idx + 1].cells[c_idx]
                cell.text = val
                for p in cell.paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(10)
                        run.font.name = "Times New Roman"

    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        run.font.size = Pt(12)
        run.font.italic = True
        run.font.name = "Times New Roman"

def add_code_block(doc, code):
    """Add code block."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.right_indent = Cm(1.0)
    run = p.add_run(code)
    run.font.name = "Consolas"
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(51, 51, 51)

def build_docx():
    """Build the main body DOCX."""
    doc = Document()

    # Page setup
    for section in doc.sections:
        section.top_margin = Cm(3.0)
        section.bottom_margin = Cm(3.0)
        section.left_margin = Cm(3.5)
        section.right_margin = Cm(2.0)

    # Default style
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(13)
    style.paragraph_format.line_spacing = 1.3
    style.paragraph_format.space_after = Pt(2)
    style.paragraph_format.first_line_indent = Cm(1.0)

    # Heading styles
    for level in range(1, 4):
        hstyle = doc.styles[f"Heading {level}"]
        hstyle.font.name = "Times New Roman"
        hstyle.font.color.rgb = None
        hstyle.font.bold = True
        if level == 1:
            hstyle.font.size = Pt(16)
        elif level == 2:
            hstyle.font.size = Pt(14)
        else:
            hstyle.font.size = Pt(13)

    for ch_name in CHAPTERS:
        text = read_chapter(ch_name)
        elements = parse_content(text)

        for elem in elements:
            etype = elem[0]

            if etype == "heading1":
                doc.add_heading(elem[1], level=1)
            elif etype == "heading2":
                doc.add_heading(elem[1], level=2)
            elif etype == "heading3":
                doc.add_heading(elem[1], level=3)
            elif etype == "image":
                add_image(doc, elem[1], elem[2])
            elif etype == "table":
                add_table(doc, elem[1], elem[2])
            elif etype == "code":
                add_code_block(doc, elem[1])
            elif etype == "hr":
                doc.add_paragraph().paragraph_format.space_before = Pt(12)
                doc.add_paragraph().paragraph_format.space_after = Pt(12)
            elif etype == "blank":
                doc.add_paragraph("")
            elif etype == "para":
                add_formatted_paragraph(doc, elem[1])

        # Page break between chapters (except last)
        if ch_name != CHAPTERS[-1]:
            doc.add_page_break()

    return doc

def create_cover():
    """Create cover page DOCX."""
    doc = Document()

    for section in doc.sections:
        section.top_margin = Cm(3.0)
        section.bottom_margin = Cm(3.0)
        section.left_margin = Cm(3.5)
        section.right_margin = Cm(2.0)

    # Empty paragraphs for vertical spacing
    for _ in range(6):
        doc.add_paragraph("")

    # School name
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

    return doc

def combine_and_format():
    """Combine cover + body and apply final formatting."""
    print(">> Đang tạo trang bìa...")
    cover = create_cover()

    print(">> Đang xây dựng thân bài...")
    body = build_docx()

    print(">> Đang ghép bìa + thân bài...")
    from docxcompose.composer import Composer
    composer = Composer(cover)
    composer.append(body)

    FINAL_DOCX = REPORTS_DIR / "BTL_Web_K235480106035_BaoCao.docx"
    composer.save(FINAL_DOCX)

    print(">> Đang định dạng văn bản...")
    # Reopen and apply final formatting
    doc = Document(FINAL_DOCX)

    for section in doc.sections:
        section.top_margin = Cm(3.0)
        section.bottom_margin = Cm(3.0)
        section.left_margin = Cm(3.5)
        section.right_margin = Cm(2.0)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(13)
    style.paragraph_format.line_spacing = 1.3
    style.paragraph_format.space_after = Pt(2)
    style.paragraph_format.first_line_indent = Cm(1.0)

    doc.save(FINAL_DOCX)
    print(f">> Thành công! File DOCX: {FINAL_DOCX}")
    return FINAL_DOCX

def docx_to_pdf(docx_path: Path, pdf_path: Path):
    """Convert DOCX to PDF using Word COM automation."""
    print(">> Đang chuyển đổi sang PDF bằng Microsoft Word...")
    import win32com.client

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(str(docx_path.absolute()))
        doc.SaveAs(str(pdf_path.absolute()), FileFormat=17)  # 17 = wdFormatPDF
        doc.Close()
        print(f">> Thành công! File PDF: {pdf_path}")
    finally:
        word.Quit()

def main():
    FINAL_DOCX = combine_and_format()
    FINAL_PDF = REPORTS_DIR / "BTL_Web_K235480106035_BaoCao.pdf"
    docx_to_pdf(FINAL_DOCX, FINAL_PDF)

if __name__ == "__main__":
    main()