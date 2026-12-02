# -*- coding: utf-8 -*-
"""
Sinh sơ đồ triển khai Docker (Hình 4.2, mục 4.3) cho báo cáo BAITAP_LTW.

Phong cách: trắng đen (zero-color), Times New Roman, toạ độ hằng số.
Kết quả: docs/images/diagrams/d3_trien-khai-docker.png  (2100x1250, 300 DPI)

Chạy:  python docs/tools/diagram_gen/d3_deployment.py
"""

import os
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- cấu hình
W, H = 2100, 1250
DPI = 300
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (90, 90, 90)

FONT_DIR = r"C:\Windows\Fonts"
F_REG = os.path.join(FONT_DIR, "times.ttf")
F_BOLD = os.path.join(FONT_DIR, "timesbd.ttf")
F_ITAL = os.path.join(FONT_DIR, "timesi.ttf")

OUT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "images", "diagrams",
                 "d3_trien-khai-docker.png")
)


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(F_REG, size)


F_TITLE = font(F_BOLD, 34)
F_SUB = font(F_REG, 26)
F_META = font(F_REG, 24)
F_SMALL = font(F_REG, 22)
F_ITAL = font(F_ITAL, 24)
F_FRAME = font(F_BOLD, 30)

img = Image.new("RGB", (W, H), WHITE)
d = ImageDraw.Draw(img)


# ---------------------------------------------------------------- helpers
def box(x, y, w, h, radius=10, width=3, dash=False):
    if dash:
        _dashed_rect(x, y, w, h, radius, width)
    else:
        d.rounded_rectangle([x, y, x + w, y + h], radius=radius,
                            outline=BLACK, width=width, fill=WHITE)


def _dashed_rect(x, y, w, h, radius, width, seg=14, gap=10):
    # viền đứt nét: vẽ 4 cạnh bằng đoạn thẳng
    for (x1, y1, x2, y2) in (
        (x, y, x + w, y),
        (x + w, y, x + w, y + h),
        (x + w, y + h, x, y + h),
        (x, y + h, x, y),
    ):
        dashed_line(x1, y1, x2, y2, width=width, seg=seg, gap=gap)


def dashed_line(x1, y1, x2, y2, width=3, seg=14, gap=10):
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    if length == 0:
        return
    dx, dy = (x2 - x1) / length, (y2 - y1) / length
    t = 0.0
    while t < length:
        e = min(t + seg, length)
        d.line([x1 + dx * t, y1 + dy * t, x1 + dx * e, y1 + dy * e],
               fill=BLACK, width=width)
        t = e + gap


def head(x, y, direction, size=17, half=9):
    """Mũi tên tam giác, đỉnh tại (x, y)."""
    if direction == "right":
        pts = [(x, y), (x - size, y - half), (x - size, y + half)]
    elif direction == "left":
        pts = [(x, y), (x + size, y - half), (x + size, y + half)]
    elif direction == "up":
        pts = [(x, y), (x - half, y + size), (x + half, y + size)]
    else:  # down
        pts = [(x, y), (x - half, y - size), (x + half, y - size)]
    d.polygon(pts, fill=BLACK, outline=BLACK)


def arrow(pts, dash=False, width=3, label=None, label_pos=None, label_font=None):
    """Đường gấp khúc pts=[(x,y),...], mũi tên ở điểm cuối."""
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        if dash:
            dashed_line(x1, y1, x2, y2, width=width)
        else:
            d.line([x1, y1, x2, y2], fill=BLACK, width=width)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    if abs(x2 - x1) > abs(y2 - y1):
        head(x2, y2, "right" if x2 > x1 else "left")
    else:
        head(x2, y2, "down" if y2 > y1 else "up")
    if label:
        lf = label_font or F_SMALL
        tw = d.textlength(label, font=lf)
        lx, ly = label_pos
        d.rectangle([lx - 4, ly - 3, lx + tw + 4, ly + 26], fill=WHITE)
        d.text((lx, ly), label, font=lf, fill=BLACK)


def center_text(cx, y, text, fnt, fill=BLACK):
    tw = d.textlength(text, font=fnt)
    d.text((cx - tw / 2, y), text, font=fnt, fill=fill)


def container_box(x, y, w, h, name, image, line3, line4=None):
    box(x, y, w, h)
    cx = x + w / 2
    center_text(cx, y + 14, name, F_TITLE)
    center_text(cx, y + 58, image, F_ITAL)
    center_text(cx, y + 92, line3, F_META)
    if line4:
        center_text(cx, y + 118, line4, F_SMALL)


# ---------------------------------------------------------------- khung VM
FX, FY, FW, FH = 40, 60, 2020, 1130
box(FX, FY, FW, FH, radius=16, width=4)
d.text((FX + 28, FY + 14), "Máy ảo Ubuntu — Docker Engine + Docker Compose",
       font=F_FRAME, fill=BLACK)

# ---------------------------------------------------------------- hàng trên: lớp vào
TOP_Y, TOP_H, TOP_W = 170, 140, 330
X1, X2, X3, X4, X5 = 120, 492, 864, 1236, 1608

container_box(X1, TOP_Y, TOP_W, TOP_H, "cloudflared-web1",
              "cloudflare/cloudflared",
              "không cổng • không volume",
              "tunnel web1 → npm:80")
container_box(X2, TOP_Y, TOP_W, TOP_H, "cloudflared-web2",
              "cloudflare/cloudflared",
              "không cổng • không volume",
              "tunnel web2 → npm:80")
container_box(X3, TOP_Y, TOP_W, TOP_H, "npm",
              "jc21/nginx-proxy-manager",
              "80, 443, 81",
              "npm_data • npm_letsencrypt")
container_box(X4, TOP_Y, TOP_W, TOP_H, "web1_app",
              "nginx:alpine",
              "không cổng",
              "bind ./web1_html (ro)")
container_box(X5, TOP_Y, TOP_W, TOP_H, "web2_app",
              "nginx:alpine",
              "không cổng",
              "bind ./web2_html (ro)")

TOP_B = TOP_Y + TOP_H  # 310

# --- lưu lượng cloudflared -> npm (hành lang phía trên)
arrow([(X1 + 165, TOP_Y), (X1 + 165, 95), (1000, 95), (1000, TOP_Y)])
arrow([(X2 + 165, TOP_Y), (X2 + 165, 118), (1058, 118), (1058, TOP_Y)])

# --- npm -> web1_app (cùng hàng)
arrow([(X3 + TOP_W, TOP_Y + 70), (X4, TOP_Y + 70)])

# --- npm -> web2_app (vòng qua hành lang trên)
arrow([(X3 + 250, TOP_Y), (X3 + 250, 141), (1780, 141), (1780, TOP_Y)])

# ---------------------------------------------------------------- nhánh phải
COL_X, COL_W, COL_H = 1560, 390, 120
NODE_Y, DB_Y, PMA_Y = 430, 590, 750
COL_R = COL_X + COL_W  # 1950

container_box(COL_X, NODE_Y, COL_W, COL_H, "nodered",
              "image tự dựng (Dockerfile)",
              "1880", "nodered_data")
container_box(COL_X, DB_Y, COL_W, COL_H, "mariadb",
              "mariadb:10.11",
              "không cổng công bố", "db_data • ./db/init (ro)")
container_box(COL_X, PMA_Y, COL_W, COL_H, "phpmyadmin",
              "phpmyadmin:latest",
              "8081", "PMA_HOST=mariadb")

# npm -> nodered
arrow([(X3 + 236, TOP_B), (X3 + 236, 400), (1520, 400), (1520, NODE_Y + 60),
       (COL_X, NODE_Y + 60)], label="HTTP /api", label_pos=(1252, 366))
# nodered -> mariadb
arrow([(COL_X + 195, NODE_Y + COL_H), (COL_X + 195, DB_Y)],
      label="mysql:3306", label_pos=(COL_X + 215, 536))
# phpmyadmin -> mariadb
arrow([(COL_X + 195, PMA_Y), (COL_X + 195, DB_Y + COL_H)],
      label="PMA_HOST", label_pos=(COL_X + 215, 694))

# ---------------------------------------------------------------- portainer
PORT_Y, PORT_H = 960, 140
container_box(120, PORT_Y, 1818, PORT_H, "portainer",
              "portainer/portainer-ce",
              "9000 • portainer_data",
              "gắn /var/run/docker.sock (đọc trạng thái mọi container)")

# ---------------------------------------------------------------- docker.sock (nét đứt)
BUS_Y = 370
TRUNK_X = 2005
STUBS = [X1 + 165, X2 + 165, X3 + 165, X4 + 165, 1870]
COL_CENTERS = [NODE_Y + 60, DB_Y + 60, PMA_Y + 60]

# thân chính: portainer -> mép phải -> lên bus
dashed_line(1938, PORT_Y + 60, TRUNK_X, PORT_Y + 60, width=3)
dashed_line(TRUNK_X, PORT_Y + 60, TRUNK_X, BUS_Y, width=3)
# bus ngang
dashed_line(STUBS[0], BUS_Y, TRUNK_X, BUS_Y, width=3)
# nhánh lên 5 container hàng trên
for sx in STUBS:
    dashed_line(sx, BUS_Y, sx, TOP_B, width=3)
    head(sx, TOP_B, "up")
# nhánh vào 3 container nhánh phải
for cy in COL_CENTERS:
    dashed_line(TRUNK_X, cy, COL_R, cy, width=3)
    head(COL_R, cy, "left")

d.text((1610, 905), "docker.sock", font=F_SMALL, fill=GREY)
d.text((1610, 930), "/var/run/docker.sock", font=F_SMALL, fill=GREY)

# ---------------------------------------------------------------- chú thích
LX, LY, LW, LH = 150, 450, 620, 200
box(LX, LY, LW, LH, radius=10, width=2)
d.text((LX + 22, LY + 14), "Chú thích", font=F_BOLD if False else F_TITLE, fill=BLACK)
d.line([LX + 22, LY + 78, LX + 120, LY + 78], fill=BLACK, width=3)
head(LX + 120, LY + 78, "right", size=14, half=7)
d.text((LX + 140, LY + 60), "lưu lượng HTTP/HTTPS, API", font=F_META, fill=BLACK)
dashed_line(LX + 22, LY + 130, LX + 120, LY + 130, width=3)
head(LX + 120, LY + 130, "right", size=14, half=7)
d.text((LX + 140, LY + 112), "docker.sock (Portainer giám sát)", font=F_META, fill=BLACK)

NX, NY, NW, NH = 150, 700, 620, 170
box(NX, NY, NW, NH, radius=10, width=2)
d.text((NX + 22, NY + 14), "Ghi chú", font=F_TITLE, fill=BLACK)
d.text((NX + 22, NY + 66), "• Mọi container chung mạng web_net (bridge).", font=F_META, fill=BLACK)
d.text((NX + 22, NY + 102), "• Gọi nhau bằng tên dịch vụ, không dùng IP.", font=F_META, fill=BLACK)

# ---------------------------------------------------------------- xuất
os.makedirs(os.path.dirname(OUT), exist_ok=True)
img.save(OUT, "PNG", dpi=(DPI, DPI), optimize=True)
print(OUT)
print("size:", img.size, "bytes:", os.path.getsize(OUT))
