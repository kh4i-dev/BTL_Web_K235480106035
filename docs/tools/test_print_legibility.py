# -*- coding: utf-8 -*-
"""Test do doc duoc cua anh so do khi in o kho 6 inch (A4, le 3.5/2.0).

Tao 1 docx tam chua anh o width=6in, xuat PDF bang Word COM, render PNG 150 DPI
de soi mat that. Chay: python docs/tools/test_print_legibility.py <anh.png> [...]
"""
import sys
from pathlib import Path

from docx import Document
from docx.shared import Inches

OUT = Path(__file__).resolve().parents[2] / "_tmp_legibility"


def build(images, out_pdf: Path):
    doc = Document()
    for img in images:
        doc.add_paragraph(img.name)
        p = doc.add_paragraph()
        p.add_run().add_picture(str(img), width=Inches(6.0))
    docx_path = out_pdf.with_suffix(".docx")
    doc.save(str(docx_path))

    import win32com.client
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    try:
        d = word.Documents.Open(str(docx_path.absolute()))
        d.SaveAs(str(out_pdf.absolute()), FileFormat=17)
        d.Close(False)
    finally:
        try:
            word.Quit()
        except Exception:
            pass
    print("pdf:", out_pdf)


def render(pdf: Path, out_dir: Path):
    import fitz
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf))
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=150)
        f = out_dir / f"page{i + 1}.png"
        pix.save(str(f))
        print("png:", f, pix.width, "x", pix.height)


if __name__ == "__main__":
    imgs = [Path(a).resolve() for a in sys.argv[1:]]
    OUT.mkdir(parents=True, exist_ok=True)
    pdf = OUT / "legibility.pdf"
    build(imgs, pdf)
    render(pdf, OUT)
