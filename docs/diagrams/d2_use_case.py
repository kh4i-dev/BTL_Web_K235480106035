#!/usr/bin/env python3
"""Rewrite d2_use_case.py with canonical compact stick figures."""
from __future__ import annotations
import subprocess, sys, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_PNG = ROOT / "docs" / "images" / "diagrams"
OUT_SVG = ROOT / "docs" / "diagrams" / "vectors"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
SCALE = 2
W, H = 1600, 900
FONT = "Arial, Helvetica, sans-serif"
NS = "http://www.w3.org/2000/svg"
HEAD_R = 10
WRIST_DY = 18       # junction thân–tay so với tâm đầu (theo check_fan_arc.ORIGIN_DY)
ARM_HALF = 16
LEG_START_DY = 32   # chân bắt đầu từ tâm đầu +32
LEG_LEN = 20
LEG_HALF = 13

def esc(t: str) -> str:
    amp = chr(38) + 'amp;'
    lt = chr(38) + 'lt;'
    gt = chr(38) + 'gt;'
    return t.replace(chr(38), amp).replace('<', lt).replace('>', gt)

def ellipse_tag(cx, cy, rx, ry):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#fff" stroke="#000" stroke-width="2"/>'

def text_line(x, y, content, fs=13, anchor="middle", fill="#000"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{fs}" fill="{fill}">{esc(content)}</text>'

def line_tag(x1, y1, x2, y2, sw=2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#000" stroke-width="{sw}"/>'

def circle_tag(cx, cy, r):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="#000" stroke-width="2"/>'

def rect_tag(x, y, w, h, rx=0, ry=0):
    attrs = [f'x="{x}"', f'y="{y}"', f'width="{w}"', f'height="{h}"',
             'fill="none"', 'stroke="#000"', 'stroke-width="2"']
    if rx:
        attrs += [f'rx="{rx}"', f'ry="{ry}"']
    return f'<rect {" ".join(attrs)}/>'

def edge_from(src_x, src_y, cx, cy, rx, ry, shrink=1.0):
    dx, dy = cx - src_x, cy - src_y
    dist = math.hypot(dx, dy)
    if dist < 1:
        return (cx + rx, cy)
    nx, ny = dx / dist, dy / dist
    best_t, best_dist = 0, 1e18
    for k in range(360):
        t_rad = math.radians(k)
        ex = cx + rx * math.cos(t_rad)
        ey = cy + ry * math.sin(t_rad)
        d = math.hypot(ex - src_x, ey - src_y)
        if d < best_dist:
            best_dist = d
            best_t = t_rad
    for k in range(360):
        t_rad = best_t + math.radians(k - 180) / 180.0
        ex = cx + rx * math.cos(t_rad)
        ey = cy + ry * math.sin(t_rad)
        d = math.hypot(ex - src_x, ey - src_y)
        if d < best_dist:
            best_dist = d
            best_t = t_rad
    ex = cx + rx * math.cos(best_t)
    ey = cy + ry * math.sin(best_t)
    sx_sh = cx + (ex - cx) * shrink
    sy_sh = cy + (ey - cy) * shrink
    return (round(sx_sh), round(sy_sh))

def actor(ax, ay, label_main, label_sub, label_anchor_x, label_anchor, name_y, sub_name_y):
    """Generate canonical compact actor SVG elements. Returns (c_body, n_labels)."""
    c = []
    o_dy = WRIST_DY  # 18
    leg_top = LEG_START_DY  # 32
    leg_bottom = leg_top + LEG_LEN  # 52
    # head
    c.append(circle_tag(ax, ay, HEAD_R))
    # body: from head bottom to just above leg top
    c.append(line_tag(ax, ay + HEAD_R, ax, ay + leg_top))
    # arms at wrist level
    c.append(line_tag(ax - ARM_HALF, ay + o_dy, ax + ARM_HALF, ay + o_dy))
    # legs
    c.append(line_tag(ax, ay + leg_top, ax - LEG_HALF, ay + leg_bottom))
    c.append(line_tag(ax, ay + leg_top, ax + LEG_HALF, ay + leg_bottom))
    n = []
    n.append(text_line(label_anchor_x, name_y, label_main, 14, label_anchor, "#000"))
    n.append(text_line(label_anchor_x, sub_name_y, label_sub, 11, label_anchor, "#555"))
    return c, n


def build() -> str:
    c, n = [], []

    # ===== TITLE =====
    n.append(text_line(800, 36, "Sơ đồ Use Case tổng quan", 22, "middle", "#000"))
    n.append(text_line(800, 60, "Hệ thống web đa dịch vụ với Docker Compose, Nginx Proxy Manager và Node-Red API", 14, "middle", "#444"))

    # ===== SYSTEM BOUNDARY =====
    c.append(rect_tag(200, 80, 1220, 720, 6, 6))
    n.append(text_line(215, 106, "Hệ thống Web Đa Dịch Vụ", 13, "start", "#000"))

    # ===================== ACTORS (canonical compact) =====================
    # Actors centered vertically around their UC cluster midpoints
    AX_L, AY_L = 120, 420    # Khách hàng — centered among UCs at 180..660
    AX_R, AY_R = 1480, 420   # Quản trị viên
    ORIGIN_LY = AY_L + WRIST_DY   # = 438
    ORIGIN_RY = AY_R + WRIST_DY   # = 438

    # LEFT ACTOR: Khách hàng
    ac_l, al_l = actor(AX_L, AY_L,
                       label_main="Khách hàng",
                       label_sub="Người dùng cuối",
                       label_anchor_x=AX_L - 5,
                       label_anchor="end",
                       name_y=AY_L + LEG_START_DY + LEG_LEN + 20,   # = 472, below feet
                       sub_name_y=AY_L + LEG_START_DY + LEG_LEN + 36)
    c.extend(ac_l); n.extend(al_l)

    # RIGHT ACTOR: Quản trị viên
    ac_r, al_r = actor(AX_R, AY_R,
                       label_main="Quản trị viên",
                       label_sub="Admin hệ thống",
                       label_anchor_x=AX_R + 5,
                       label_anchor="start",
                       name_y=AY_R + LEG_START_DY + LEG_LEN + 20,
                       sub_name_y=AY_R + LEG_START_DY + LEG_LEN + 36)
    c.extend(ac_r); n.extend(al_r)

    # ===================== USE CASES =====================
    # Customer column (left side of boundary, x~340)
    uc_customer = [
        ("dang-nhap",    340, 180, 130, 34, ["Đăng nhập /", "Đăng ký tài khoản"]),
        ("web-first",    340, 340, 135, 34, ["Truy cập Website", "Thứ nhất"]),
        ("web-second",   340, 500, 135, 34, ["Truy cập Website", "Thứ hai"]),
        ("call-api",     340, 660, 130, 34, ["Gọi API bảng điểm", "(REST endpoint)"]),
    ]
    # Admin columns (right side of boundary)
    uc_admin_tall = [
        ("config-proxy",  1100, 180, 145, 34, ["Cấu hình Nginx", "Proxy và tên miền"]),
        ("monitor",        950,  340, 145, 34, ["Giám sát container", "Docker logs"]),
    ]
    uc_admin_low = [
        ("api-flow",      1100, 500, 145, 34, ["Thiết kế luồng", "API Node-Red"]),
        ("data-mgmt",      950,  660, 145, 34, ["Quản trị dữ liệu", "MySQL backup"]),
        ("cloudflare",    1250,  660, 155, 34, ["Bảo mật DNS qua", "CloudFlare Tunnel"]),
    ]

    all_ucs = uc_customer + uc_admin_tall + uc_admin_low

    for sid, cx, cy, rx, ry, lines in all_ucs:
        c.append(ellipse_tag(cx, cy, rx, ry))
        lh = 16
        th = len(lines) * lh
        sy = cy - th // 2
        for i, ln in enumerate(lines):
            ny = sy + i * lh + 4
            n.append(text_line(cx, ny, ln, 13, "middle", "#000"))

    # ===================== ASSOCIATIONS =====================
    c.append(line_tag(AX_L, ORIGIN_LY, *edge_from(AX_L, ORIGIN_LY, 340, 180, 130, 34)))
    c.append(line_tag(AX_L, ORIGIN_LY, *edge_from(AX_L, ORIGIN_LY, 340, 340, 135, 34)))
    c.append(line_tag(AX_L, ORIGIN_LY, *edge_from(AX_L, ORIGIN_LY, 340, 500, 135, 34)))
    c.append(line_tag(AX_L, ORIGIN_LY, *edge_from(AX_L, ORIGIN_LY, 340, 660, 130, 34)))

    c.append(line_tag(AX_R, ORIGIN_RY, *edge_from(AX_R, ORIGIN_RY, 1100, 180, 145, 34)))
    c.append(line_tag(AX_R, ORIGIN_RY, *edge_from(AX_R, ORIGIN_RY, 950,  340, 145, 34)))
    c.append(line_tag(AX_R, ORIGIN_RY, *edge_from(AX_R, ORIGIN_RY, 1100, 500, 145, 34)))
    c.append(line_tag(AX_R, ORIGIN_RY, *edge_from(AX_R, ORIGIN_RY, 950,  660, 145, 34)))
    c.append(line_tag(AX_R, ORIGIN_RY, *edge_from(AX_R, ORIGIN_RY, 1250, 660, 155, 34)))

    parts = [
        f'<svg xmlns="{NS}" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">',
        '<rect width="' + str(W) + '" height="' + str(H) + '" fill="#fff"/>',
        '\n'.join(c),
        '\n'.join(n),
        '</svg>',
    ]
    svg = '\n'.join(parts)
    return svg

def main() -> int:
    OUT_PNG.mkdir(parents=True, exist_ok=True)
    OUT_SVG.mkdir(parents=True, exist_ok=True)
    p_svg = OUT_SVG / "d2_use-case-tong-quan.svg"
    p_png = OUT_PNG / "d2_use-case-tong-quan.png"
    p_svg.write_text(build(), encoding="utf-8")
    subprocess.run([str(CHROME), "--headless=new", "--disable-gpu",
                    f"--force-device-scale-factor={SCALE}",
                    f"--window-size={W},{H}", f"--screenshot={p_png}",
                    "--hide-scrollbars", "--default-background-color=FFFFFFFF",
                    p_svg.as_uri()], check=True)
    sz_svg, sz_png = p_svg.stat().st_size, p_png.stat().st_size
    print(f"OK  {p_svg.name} ({sz_svg}B) + {p_png.name} ({sz_png}B)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
