# -*- coding: utf-8 -*-
"""Sinh lược đồ thực thể kết hợp (ERD) cho CSDL API - Hình 4.4.

Bốn bảng: lop, sinhvien, monhoc, diemthi. Trắng đen, Times New Roman,
toạ độ hằng số, render 2x rồi hạ mẫu để nét mượt.

Chạy: python docs/tools/diagram_gen/d6_erd.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- hằng số
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "images" / "diagrams" / "d6_erd-co-so-du-lieu.png"

W, H = 2400, 1700          # khung cuối (pixel)
SS = 2                     # supersampling
DPI = 300

FONT_DIR = Path(r"C:\Windows\Fonts")
FONT_REG = FONT_DIR / "times.ttf"
FONT_BOLD = FONT_DIR / "timesbd.ttf"
FONT_ITALIC = FONT_DIR / "timesi.ttf"

# bảng: (x, y, rộng, tiêu đề, các cột, ghi chú chân bảng)
TABLE_W = 660
HEADER_H = 104
ROW_H = 84
FOOTER_H = 88

LOP = (90, 672)
SINHVIEN = (870, 120)
MONHOC = (870, 1140)
DIEMTHI = (1650, 586)

COLS = {
    "lop": [
        ("id", "PK, AUTO_INCREMENT", True),
        ("ma_lop", "UNIQUE, NOT NULL", False),
        ("ten_lop", "NOT NULL", False),
    ],
    "monhoc": [
        ("id", "PK, AUTO_INCREMENT", True),
        ("ma_mh", "UNIQUE, NOT NULL", False),
        ("ten_mh", "NOT NULL", False),
        ("so_tin_chi", "INT, NOT NULL", False),
    ],
    "sinhvien": [
        ("id", "PK, AUTO_INCREMENT", True),
        ("ho_ten", "NOT NULL", False),
        ("lop_id", "FK\u2192 lop.id (NULL)", False),
        ("ngay_tao", "TIMESTAMP, NOT NULL", False),
    ],
    "diemthi": [
        ("id", "PK, AUTO_INCREMENT", True),
        ("sinhvien_id", "FK\u2192 sinhvien.id", False),
        ("monhoc_id", "FK\u2192 monhoc.id", False),
        ("diem_10", "DECIMAL(4,2), NOT NULL", False),
    ],
}

FOOTER_DIEMTHI = "UNIQUE uk_sv_mh (sinhvien_id, monhoc_id)"


# ---------------------------------------------------------------- tiện ích
_font_cache = {}


def font(path, size):
    key = (str(path), size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(str(path), size * SS)
    return _font_cache[key]


def sc(v):
    return int(round(v * SS))


def fit_font(path, size, text, max_w):
    """Giảm cỡ chữ tới khi chuỗi vừa bề rộng cho trước (đơn vị thiết kế)."""
    while size > 18:
        f = font(path, size)
        if f.getlength(text) / SS <= max_w:
            return f
        size -= 1
    return font(path, size)


class Canvas:
    def __init__(self):
        self.img = Image.new("L", (W * SS, H * SS), 255)
        self.d = ImageDraw.Draw(self.img)

    def rect(self, x, y, w, h, fill=255, outline=0, width=3):
        self.d.rectangle(
            [sc(x), sc(y), sc(x + w), sc(y + h)],
            fill=fill,
            outline=outline,
            width=max(1, sc(width)),
        )

    def line(self, x1, y1, x2, y2, fill=0, width=3):
        self.d.line(
            [sc(x1), sc(y1), sc(x2), sc(y2)],
            fill=fill,
            width=max(1, sc(width)),
        )

    def text(self, x, y, s, f, fill=0, anchor="lm"):
        self.d.text((sc(x), sc(y)), s, font=f, fill=fill, anchor=anchor)

    def text_w(self, s, f):
        return f.getlength(s) / SS


# ---------------------------------------------------------------- bảng
def draw_table(cv, pos, title, cols, footer=None):
    x, y = pos
    h = HEADER_H + ROW_H * len(cols) + (FOOTER_H if footer else 0)

    cv.rect(x, y, TABLE_W, h, fill=255, outline=0, width=3)
    cv.rect(x, y, TABLE_W, HEADER_H, fill=242, outline=0, width=0)
    cv.line(x, y + HEADER_H, x + TABLE_W, y + HEADER_H, width=2)

    cv.text(x + TABLE_W / 2, y + HEADER_H / 2, title,
            font(FONT_BOLD, 58), anchor="mm")

    pad = 26
    for i, (name, note, pk) in enumerate(cols):
        cy = y + HEADER_H + ROW_H * i + ROW_H / 2
        f_note = fit_font(FONT_REG, 40, note, 250)
        note_w = cv.text_w(note, f_note)
        f_name = font(FONT_BOLD if pk else FONT_REG, 50)
        name_w = cv.text_w(name, f_name)

        cv.text(x + pad, cy, name, f_name)
        if pk:
            cv.line(x + pad, cy + 27, x + pad + name_w, cy + 27, width=2)

        cv.text(x + TABLE_W - pad, cy, note, f_note, fill=30, anchor="rm")

        if i < len(cols) - 1:
            ly = y + HEADER_H + ROW_H * (i + 1)
            cv.line(x, ly, x + TABLE_W, ly, fill=175, width=1)

    if footer:
        fy = y + HEADER_H + ROW_H * len(cols)
        cv.line(x, fy, x + TABLE_W, fy, width=1)
        f = fit_font(FONT_ITALIC, 34, footer, TABLE_W - 2 * pad)
        cv.text(x + TABLE_W / 2, fy + FOOTER_H / 2, footer, f, anchor="mm")

    return h


# ---------------------------------------------------------------- quan hệ
def elbow(cv, pts):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        cv.line(x1, y1, x2, y2, width=3)


def cardinal(cv, x, y, s):
    f = font(FONT_BOLD, 48)
    cv.text(x, y, s, f, anchor="mm")


# ---------------------------------------------------------------- dựng hình
def build():
    cv = Canvas()

    # đường nối vẽ trước để viền bảng che đầu mút
    # 1) lop.id -> sinhvien.lop_id
    elbow(cv, [(750, 818), (810, 818), (810, 434), (870, 434)])
    # 2) sinhvien.id -> diemthi.sinhvien_id
    elbow(cv, [(1530, 266), (1590, 266), (1590, 816), (1650, 816)])
    # 3) monhoc.id -> diemthi.monhoc_id
    elbow(cv, [(1530, 1286), (1590, 1286), (1590, 900), (1650, 900)])

    draw_table(cv, LOP, "lop", COLS["lop"])
    draw_table(cv, SINHVIEN, "sinhvien", COLS["sinhvien"])
    draw_table(cv, MONHOC, "monhoc", COLS["monhoc"])
    draw_table(cv, DIEMTHI, "diemthi", COLS["diemthi"], FOOTER_DIEMTHI)

    # nhãn bản số (1 phía cha, N phía con)
    cardinal(cv, 780, 786, "1")
    cardinal(cv, 842, 402, "N")
    cardinal(cv, 1560, 234, "1")
    cardinal(cv, 1622, 784, "N")
    cardinal(cv, 1560, 1254, "1")
    cardinal(cv, 1622, 868, "N")

    return cv


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cv = build()
    img = cv.img.resize((W, H), Image.LANCZOS)
    img.save(OUT, "PNG", dpi=(DPI, DPI), optimize=True)
    print(f"OK {OUT} {W}x{H} {OUT.stat().st_size} bytes")


if __name__ == "__main__":
    main()
