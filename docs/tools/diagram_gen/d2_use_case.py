"""Sinh sơ đồ Use Case tổng quan (D2) cho báo cáo - trắng đen, toạ độ cứng.

Khách (trái) và Quản trị viên (phải), các use case trong ellipse ở giữa.
Xuất PNG 300 DPI. Chạy: python docs/tools/diagram_gen/d2_use_case.py
Ra:   docs/images/diagrams/d2_use-case-tong-quan.png
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 1100
SS = 2
DPI = (300, 300)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (70, 70, 70)
FONT_DIR = "C:/Windows/Fonts"

OUT = Path(__file__).resolve().parents[3] / "docs" / "images" / "diagrams" / "d2_use-case-tong-quan.png"

def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(f"{FONT_DIR}/times.ttf", size)

F_TITLE = font(f"{FONT_DIR}/timesbd.ttf", 34)
F_SUB   = font(f"{FONT_DIR}/times.ttf",  24)
F_ACTOR = font(f"{FONT_DIR}/timesbd.ttf", 26)
F_UC    = font(f"{FONT_DIR}/times.ttf",  22)

# ---------------------------------------------------------------------------
# Layout constants (all multiplied by SS internally; here stored unscaled)
# ---------------------------------------------------------------------------
ML, MR      = 100, 100           # left/right margins
ACT_X_LEFT  = ML + 70            # actor left x
ACT_X_RIGHT = W - ML - 70        # actor right x
ACT_TOP     = 160                # head top y
ACT_HEAD_R  = 20                 # head radius
ACT_BODYLEN = 80                 # body length
ACT_ARM_Y   = ACT_TOP + ACT_HEAD_R + 20
ACT_LEGLEN  = 50                 # leg length
ACT_FOOT_Y  = ACT_TOP + ACT_HEAD_R + ACT_BODYLEN + ACT_LEGLEN
WRIST_Y     = ACT_TOP + ACT_HEAD_R + ACT_BODYLEN + 10  # association origin

UC_CX       = W // 2             # center column x
UC_W        = 300                # ellipse width
UC_H        = 60                 # ellipse height
UC_SPACING  = 110                # vertical spacing between UC centers
UC_START_Y  = 200                # first UC center y

TITLE_Y     = 60
SUBTITLE_Y  = 105

def wrap_text(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = cur + (" " if cur else "") + w
        bb = draw.textbbox((0, 0), test, font=f)
        if bb[2] - bb[0] > max_w and cur:
            lines.append(cur); cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines if lines else [text]

def draw_actor(draw, cx, top):
    r = ACT_HEAD_R
    # head
    draw.ellipse([cx-r, top, cx+r, top+2*r], fill=WHITE, outline=BLACK, width=2)
    # body
    draw.line([(cx, top+2*r), (cx, top+2*r+ACT_BODYLEN)], fill=BLACK, width=3)
    # arms
    draw.line([(cx-35, ACT_ARM_Y), (cx+35, ACT_ARM_Y)], fill=BLACK, width=3)
    # legs
    draw.line([(cx, top+2*r+ACT_BODYLEN), (cx-28, ACT_FOOT_Y)], fill=BLACK, width=3)
    draw.line([(cx, top+2*r+ACT_BODYLEN), (cx+28, ACT_FOOT_Y)], fill=BLACK, width=3)
    # label
    draw.text((cx-40, ACT_FOOT_Y+10), "Khách" if cx < W//2 else "Quản trị viên",
              fill=BLACK, font=F_ACTOR)
    sub = "Người dùng cuối" if cx < W//2 else "Quản trị hệ thống"
    bb = draw.textbbox((0, 0), sub, font=F_SUB)
    draw.text((cx - (bb[2]-bb[0])//2, ACT_FOOT_Y + 40), sub, fill=GREY, font=F_SUB)
    return cx, WRIST_Y

def uc_bbox(cx, cy):
    return (cx-UC_W//2, cy-UC_H//2, cx+UC_W//2, cy+UC_H//2)

def draw_uc(draw, cx, cy, text):
    draw.ellipse(uc_bbox(cx, cy), fill=WHITE, outline=BLACK, width=2)
    lines = wrap_text(draw, text, F_UC, UC_W - 16)
    lh = F_UC.size + 3
    th = len(lines) * lh
    sy = cy - th//2
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=F_UC)
        tw = bb[2]-bb[0]
        draw.text((cx-tw//2, sy), ln, fill=BLACK, font=F_UC)
        sy += lh

def connect(draw, ax, ay, ux, uy):
    dx, dy = ux-ax, uy-ay
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    nx, ny = dx/dist, dy/dist
    ex, ey = ux - nx*80, uy - ny*80
    draw.line([(ax, ay), (ex, ey)], fill=BLACK, width=2)

def main():
    img = Image.new("RGB", (W*SS, H*SS), WHITE)
    d = ImageDraw.Draw(img)
    def sf(f, s):
        return font(f, s*SS)
    F_T  = sf(f"{FONT_DIR}/timesbd.ttf", 34)
    F_S  = sf(f"{FONT_DIR}/times.ttf",   24)
    F_A  = sf(f"{FONT_DIR}/timesbd.ttf", 26)
    F_U  = sf(f"{FONT_DIR}/times.ttf",   22)

    # Title
    t = "Sơ đồ Use Case tổng quan"
    bb = d.textbbox((0,0), t, font=F_T)
    d.text(((W*SS - (bb[2]-bb[0]))//2, TITLE_Y*SS), t, fill=BLACK, font=F_T)
    st = "Hệ thống web đa dịch vụ với Docker Compose"
    bb2 = d.textbbox((0,0), st, font=F_S)
    d.text(((W*SS - (bb2[2]-bb2[0]))//2, SUBTITLE_Y*SS), st, fill=GREY, font=F_S)

    # Draw actors
    left_ax, left_ay = draw_actor(d, ACT_X_LEFT*SS, ACT_TOP*SS)
    right_ax, right_ay = draw_actor(d, ACT_X_RIGHT*SS, ACT_TOP*SS)

    # UC definitions: (relative_x_from_center, row_index, text)
    ucs = [
        (-1, 0, "Xem website thứ nhất"),
        (-1, 1, "Xem website thứ hai"),
        (-1, 2, "Gọi API bảng điểm"),
        ( 1, 0, "Cấu hình proxy & tên miền"),
        ( 1, 1, "Thiết kế luồng API"),
        ( 1, 2, "Quản trị dữ liệu"),
        ( 0, 3, "Giám sát container"),
    ]
    for rx, row, txt in ucs:
        cx = (UC_CX + rx * (UC_W//2 + 20))*SS
        cy = (UC_START_Y + row * UC_SPACING)*SS
        draw_uc(d, cx, cy, txt)
        # connect to appropriate actor
        if rx <= 0:
            connect(d, left_ax, left_ay, cx, cy)
        if rx >= 0:
            connect(d, right_ax, right_ay, cx, cy)

    # Downsample 2x -> original size
    small = img.resize((W, H), Image.LANCZOS)
    small.save(str(OUT), dpi=DPI)
    sz = OUT.stat().st_size
    print(f"Wrote {OUT}  {small.size}  {sz} bytes")

if __name__ == "__main__":
    main()
