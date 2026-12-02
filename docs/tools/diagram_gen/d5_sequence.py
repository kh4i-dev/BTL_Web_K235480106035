"""
Sequence diagram generator — D5: Tuần tự gọi API CORS
-----------------------------------------------------
Vẽ biểu đồ tuần tự chuỗi gọi API qua đường dẫn tương đối (Mục 3.5 chương 4).
White-background, black grayscale, Times New Roman.
No embedded caption. Targets docs/images/diagrams/d5_tuan-tu-goi-api-cors.png.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Configuration — absolute constants
# ---------------------------------------------------------------------------
OUTPUT_DIR    = Path(__file__).resolve().parents[2] / "images" / "diagrams"
OUTPUT_FILE   = OUTPUT_DIR / "d5_tuan-tu-goi-api-cors.png"
DPI           = (300, 300)

FONT_BASE     = Path(__file__).resolve().parents[4] / "Windows" / "Fonts"
F_BOLD        = str(FONT_BASE / "timesbd.ttf")
F_REG         = str(FONT_BASE / "times.ttf")

# Canvas
W             = 2600
H             = 2440

# Margins / headers
MARGIN_X      = 130
HEADER_Y      = 60
HEADER_H      = 104
BOX_W         = 255
BOX_H         = 92
LIFELINE_Y0   = HEADER_Y + HEADER_H + 6

# Font sizes
ACTOR_F       = 46
ACTOR_SUB_F   = 32
MSG_F         = 44
SMALL_F       = 34
FRAME_F       = 38

# Frame geometry
MAIN_FRAME_Y0   = HEADER_Y + HEADER_H + 38          # top of frame 1
STATIC_FRAME_Y0 = MAIN_FRAME_Y0 + 185               # top of frame 2

# Row spacings
MAIN_ROW_H      = 96
STATIC_ROW_H    = 78

# Activation / loop
ACT_X_HALF      = 10   # half-width of activation rectangle (total 20)
ACT_PAD_TOP     = 8
ACT_PAD_BOT     = 10
SELF_LOOP_W     = 30
SELF_LOOP_H     = 50
SELF_LABEL_GAP  = 8
ARROW_HEAD_LEN  = 20
ARROW_HEAD_HW   = 8
REPLY_HEAD_LEN  = 16
REPLY_HEAD_HW   = 8

# Max label width (pixels) before wrapping; white-backfill prevents overlap artifacts
MAX_LABEL_W     = 1100

# Colours (pure grayscale)
WHITE           = (255, 255, 255)
BLACK           = (0, 0, 0)
LIFELINE_COLOR  = (90, 90, 90)
BACKING         = (255, 255, 255)


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def centre_rect(x_center: int, w: int, y_top: int, y_bot: int) -> tuple:
    """Return (x0, y0, x1, y1) centred horizontally."""
    return (x_center - w // 2, y_top, x_center + (w + 1) // 2, y_bot)


# ---------------------------------------------------------------------------
# Lifelines definition — ordered left-to-right, names split at '/'
# ---------------------------------------------------------------------------
ACTORS = [
    ("Browser", "trình duyệt"),
    ("Cloudflare", "edge"),
    ("Tunnel web2", "cloudflared"),
    ("NPM", "Nginx Proxy Manager"),
    ("web2_app", "website tĩnh"),
    ("Node-RED", "flow API"),
    ("Node mysql", "trong Node-RED"),
    ("MariaDB", "btvn_db"),
]

SPAN = (W - 2 * MARGIN_X) / (len(ACTORS) - 1)
LX = [int(MARGIN_X + i * SPAN) for i in range(len(ACTORS))]


# ---------------------------------------------------------------------------
# Message definitions
# ---------------------------------------------------------------------------
class Msg:
    def __init__(self, frm, to, label, kind="sync", y=None):
        self.frm = frm
        self.to  = to
        self.label = label
        self.kind  = kind          # "sync" | "reply"
        self.y     = y


SYNC = "sync"
REPL = "reply"

main_msgs: list[Msg] = [
    Msg(0, 1, "GET /api/diemthi", SYNC),                        # r0
    Msg(1, 2, "HTTPS (tunnel)", SYNC),                          # r1
    Msg(2, 3, "http://npm:80", SYNC),                           # r2
    Msg(3, 5, "location /api → nodered:1880", SYNC),            # r3
    Msg(5, 6, "msg.topic = SELECT", SYNC),                      # r4
    Msg(6, 7, "JOIN 3 bảng", SYNC),                             # r5
    Msg(7, 6, "20 dòng kết quả", REPL),                         # r6
    Msg(6, 5, "msg.payload = rows", REPL),                      # r7
    Msg(5, 5, "quy đổi điểm (hệ 10→chữ, hệ 4)", SYNC, None),   # r8 — self
    Msg(5, 3, "HTTP 200 {ok:true}", REPL),                      # r9
    Msg(3, 2, "200 JSON", REPL),                                # r10
    Msg(2, 1, "200 JSON", REPL),                                # r11
    Msg(1, 0, "200 JSON — cùng nguồn gốc, không CORS", REPL),   # r12
    Msg(0, 0, "JS duyệt mảng, dựng bảng", SYNC, None),          # r13 — self
]

static_msgs: list[Msg] = [
    Msg(0, 1, "GET /", SYNC),                                   # s0
    Msg(1, 2, "HTTPS", SYNC),                                   # s1
    Msg(2, 3, "http://npm:80", SYNC),                           # s2
    Msg(3, 4, "location / → web2_app:80", SYNC),                # s3
    Msg(4, 3, "200 text/html", REPL),                           # s4
    Msg(3, 0, "200 HTML (ngược dòng)", REPL),                   # s5 long
]


# ---------------------------------------------------------------------------
# Compute y positions for all messages
# ---------------------------------------------------------------------------
for ri, msg in enumerate(main_msgs):
    if msg.y is None:
        msg.y = MAIN_FRAME_Y0 + ri * MAIN_ROW_H

for ri, msg in enumerate(static_msgs):
    if msg.y is None:
        msg.y = STATIC_FRAME_Y0 + ri * STATIC_ROW_H



# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def wrap_text(draw, text, font, max_w):
    """Split *text* into at most two lines fitting *max_w*. Return list."""
    if draw.textbbox((0, 0), text, font=font)[2] <= max_w:
        return [text]
    # Find split point near midpoint that lands on a space-like delimiter.
    mid = len(text) // 2
    candidates = []
    for idx in range(mid, max(0, mid - 20), -1):
        if text[idx] in (' ', '/', '→'):
            candidates.append(idx)
    if not candidates:
        candidates.append(mid)
    sep = candidates[0]
    l1 = text[:sep].rstrip()
    l2 = text[sep:].lstrip()
    return [l1, l2] if l2 else [l1]


def draw_backfill_and_label(draw, tx, ty, text_lines, font):
    """Fill a white rectangle behind text, then render the text."""
    x0 = tx
    y_start = ty
    total_h = 0
    for ln in text_lines:
        bb = draw.textbbox((0, 0), ln, font=font)
        _, _, rw, rh = bb
        # Extend previous line box vertically to include current gap (skip between lines handled externally)
        if total_h > 0:
            pass
        total_h += rh
    y_end = ty + total_h
    pad = 5
    max_rw = max(draw.textbbox((0, 0), l, font=font)[2] for l in text_lines)
    draw.rectangle([x0 - pad, y_start - pad - 2, x0 + max_rw + pad + 2, y_end + pad], fill=BACKING)
    cy = y_start
    for ln in text_lines:
        draw.text((tx, cy), ln, fill=BLACK, font=font)
        bb = draw.textbbox((0, 0), ln, font=font)
        cy += bb[3] - bb[1] + 3


def center_label_x(frm_idx, to_idx, row_y, msg_label):
    """Return left-aligned x for label centered on the arrow span at row_y."""
    fx = LX[frm_idx]
    tx = LX[to_idx]
    arrow_cx = (fx + tx) / 2
    fw = load_font(F_REG, MSG_F)
    lines = wrap_text(img_draw, msg_label, fw, MAX_LABEL_W)
    tw = max(img_draw.textbbox((0, 0), l, font=fw)[2] for l in lines)
    return int(arrow_cx - tw / 2)


def label_at(y, text, font_size=MSG_F):
    """Centered placeholder — real computation happens in caller."""
    pass  # see below


def draw_arrow_head(draw, x, y, direction, kind, length, hw):
    """
    Draw an arrowhead at *(x,y)* pointing along +/-x axis (*direction* 1 or -1).
    *kind*: "sync" = filled triangle, "reply" = open chevron (two lines).
    """
    cx, cy = x, y
    if kind == SYNC:
        tri = [
            (cx, cy),
            (cx - direction * length, cy - hw),
            (cx - direction * length, cy + hw),
        ]
        draw.polygon(tri, fill=BLACK)
    else:
        tip_x = cx - direction * length
        draw.line([(cx, cy), (tip_x, cy - hw)], fill=BLACK, width=2)
        draw.line([(cx, cy), (tip_x, cy + hw)], fill=BLACK, width=2)


def draw_dash_line(draw, x0, y0, x1, y1):
    """Stipple/dash a line with moderate dash pattern."""
    dx = x1 - x0
    dy = y1 - y0
    seg_len = 10
    gap_len = 6
    d = math.sqrt(dx * dx + dy * dy)
    if d == 0:
        return
    nx, ny = dx / d, dy / d
    t = 0.0
    while t < d:
        seg = min(seg_len, d - t)
        ax = x0 + nx * t
        ay = y0 + ny * t
        bx = x0 + nx * (t + seg)
        by = y0 + ny * (t + seg)
        draw.line([(ax, ay), (bx, by)], fill=LIFELINE_COLOR, width=1)
        t += seg + gap_len


# ---------------------------------------------------------------------------
# Layout & drawing
# ---------------------------------------------------------------------------
img = Image.new("RGB", (W, H), WHITE)
img_draw = ImageDraw.Draw(img)

f_actor     = load_font(F_BOLD, ACTOR_F)
f_actor_sub = load_font(F_REG, ACTOR_SUB_F)
f_msg       = load_font(F_REG, MSG_F)
f_frame     = load_font(F_BOLD, FRAME_F)
f_small     = load_font(F_REG, SMALL_F)

# --- Background lifelines (full vertical dashed) --------------------------
for x in LX:
    draw_dash_line(img_draw, x, LIFELINE_Y0, x, H - 70)

# --- Header participant boxes ---------------------------------------------
for idx, (name, sub) in enumerate(ACTORS):
    cx = LX[idx]
    x0 = cx - BOX_W // 2
    y0 = HEADER_Y
    y1 = HEADER_Y + BOX_H
    img_draw.rectangle([x0, y0, x0 + BOX_W, y1], outline=BLACK, width=2)
    # Name (first line)
    img_draw.text((cx, y0 + 14), name, fill=BLACK, font=f_actor)
    # Subtitle wrapped if needed
    lines = wrap_text(img_draw, sub, f_actor_sub, BOX_W - 8)
    cy = y0 + 14 + f_actor.size + 6
    for ln in lines:
        img_draw.text((cx, cy), ln, fill=BLACK, font=f_actor_sub)
        cy += f_actor_sub.size + 3

# --- Frame outlines -------------------------------------------------------
def draw_frame(draw, top, bottom, left, right, title, title_offset_x=20):
    """Dashed rounded-ish frame with a tabbed title on top-left border."""
    # Solid background so the top border segment under the title looks covered
    img_draw.rectangle([left, top, right, bottom + 1], outline=None)
    draw_dash_line(draw, left, top, right, top)
    draw_dash_line(draw, left, top, left, bottom)
    draw_dash_line(draw, right, top, right, bottom)
    draw_dash_line(draw, left, bottom, right, bottom)
    # Title tab (white backing covering part of the top border)
    tf = f_frame
    bb = draw.textbbox((0, 0), title, font=tf)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tab_x = left + title_offset_x
    tab_y = top - 4
    draw.rectangle([tab_x - 4, tab_y, tab_x + tw + 6, tab_y + th + 8], fill=WHITE)
    draw.text((tab_x, tab_y + 2), title, fill=BLACK, font=tf)


draw_frame(img_draw, MAIN_FRAME_Y0, MAIN_FRAME_Y0 + 1560, MARGIN_X, W - MARGIN_X,
           "Luồng chính — gọi API /api/diemthi (cùng nguồn gốc)")
draw_frame(img_draw, STATIC_FRAME_Y0, STATIC_FRAME_Y0 + 490, MARGIN_X, W - MARGIN_X,
           "Luồng phụ — tải website tĩnh (web2_app)")

# --- Activation boxes (drawn atop dashed lifelines) -----------------------
def activate(row_indices, actor_idx):
    """Compute activation y-range from a list of (row_idx, msg) tuples."""
    if not row_indices:
        return None
    ys = [msg.y for _, msg in row_indices
          if msg is not None and getattr(msg, 'y', None) is not None]
    if not ys:
        return None
    y0 = min(ys) - ACT_PAD_TOP
    y1 = max(ys) + ACT_PAD_BOT
    return y0, y1

# Main activations
act_map_main = {i: activate([(ri, m) for ri, m in enumerate(main_msgs) if m.kind == SYNC or (m.kind == REPL and (m.frm == i or m.to == i))], i)
                 for i in range(len(ACTORS))}
# Simpler: explicit ranges per lifeline
main_acts = {
    0: (240 - ACT_PAD_TOP, 1488 + ACT_PAD_BOT),   # Browser  all main
    1: (240 - ACT_PAD_TOP, 1392 + ACT_PAD_BOT),   # Cloudflare
    2: (336 - ACT_PAD_TOP, 1296 + ACT_PAD_BOT),   # Tunnel
    3: (432 - ACT_PAD_TOP, 1200 + ACT_PAD_BOT),   # NPM
    4: (2058 - ACT_PAD_TOP, 2134 + ACT_PAD_BOT),  # web2_app — ONLY in static (handled separately)
    5: (528 - ACT_PAD_TOP, 1104 + ACT_PAD_BOT),   # Node-RED
    6: (624 - ACT_PAD_TOP, 912 + ACT_PAD_BOT),    # Node mysql
    7: (720 - ACT_PAD_TOP, 816 + ACT_PAD_BOT),    # MariaDB
}
static_acts = {
    0: (1830 - ACT_PAD_TOP, 2210 + ACT_PAD_BOT),   # Browser
    1: (1830 - ACT_PAD_TOP, 1982 + ACT_PAD_BOT),   # CF
    2: (1906 - ACT_PAD_TOP, 1982 + ACT_PAD_BOT),   # Tunnel
    3: (1982 - ACT_PAD_TOP, 2210 + ACT_PAD_BOT),   # NPM
    4: (2058 - ACT_PAD_TOP, 2134 + ACT_PAD_BOT),   # web2_app
}

for act_dict in (main_acts, static_acts):
    for ai, (y0, y1) in act_dict.items():
        cx = LX[ai]
        img_draw.rectangle([cx - ACT_X_HALF, y0, cx + ACT_X_HALF, y1],
                           fill=WHITE, outline=BLACK, width=2)

# --- Arrows & labels -------------------------------------------------------
all_msgs = [(main_msgs, MAIN_FRAME_Y0)]  # we just use precomputed y in msg objects

def draw_msg_pair(msg_list, label_style=MSG_F):
    for msg in msg_list:
        fm, to = msg.frm, msg.to
        fx, tx = LX[fm], LX[to]
        my = msg.y

        if fm == to:
            # Self-loop on right side of lifeline
            sx = fx + ACT_X_HALF + 2
            ey = my - ACT_PAD_TOP          # top of loop
            draw_dash_line(img_draw, sx, ey, sx, ey + SELF_LOOP_H)
            img_draw.line([(sx, ey), (sx + SELF_LOOP_W, ey)], fill=BLACK, width=2)
            img_draw.line([(sx + SELF_LOOP_W, ey), (sx + SELF_LOOP_W, ey + SELF_LOOP_H)], fill=BLACK, width=2)
            draw_arrow_head(img_draw, sx + SELF_LOOP_W, ey + SELF_LOOP_H, -1, SYNC, ARROW_HEAD_LEN, ARROW_HEAD_HW)
            # Label to the right of loop
            lbl_x = sx + SELF_LOOP_W + SELF_LABEL_GAP
            lbl_font = f_msg if msg.kind == SYNC else f_small
            lines = wrap_text(img_draw, msg.label, lbl_font, MAX_LABEL_W - (lbl_x - MARGIN_X))
            draw_backfill_and_label(img_draw, lbl_x, my - 10, lines, lbl_font)
            continue

        # Regular arrow
        if msg.kind == SYNC:
            x_start = fx + ACT_X_HALF + 1
            x_end   = tx - ACT_X_HALF - 1
            # line style
            img_draw.line([(x_start, my), (x_end, my)], fill=BLACK, width=2)
            draw_arrow_head(img_draw, x_end, my, 1, SYNC, ARROW_HEAD_LEN, ARROW_HEAD_HW)
            # label above line
            fw = f_msg
            lbl_x = center_label_x(fm, to, my, msg.label)
            lines = wrap_text(img_draw, msg.label, fw, MAX_LABEL_W)
            draw_backfill_and_label(img_draw, lbl_x, my - 14 - fw.size, lines, fw)
        else:
            # Reply: dashed, heading left (typically to_x < from_x)
            # Determine visual direction based on x ordering
            if tx < fx:
                x_start, x_end = fx - ACT_X_HALF - 1, tx + ACT_X_HALF + 1
                dir = -1
            else:
                x_start, x_end = tx + ACT_X_HALF + 1, fx - ACT_X_HALF - 1
                dir = 1
            # Ensure x_start < x_end always for dashLine helper (it uses parametric t)
            if x_start > x_end:
                x_start, x_end = x_end, x_start
                dir = -dir
            draw_dash_line(img_draw, x_start, my, x_end, my)
            tip_x = fx - ACT_X_HALF - 1 if msg.frm > msg.to else tx + ACT_X_HALF + 1
            draw_arrow_head(img_draw, tip_x, my, dir, REPL, REPLY_HEAD_LEN, REPLY_HEAD_HW)
            # label centered above line
            arrow_cx = (LX[msg.frm] + LX[msg.to]) / 2
            fw = f_small
            lbl_x = int(arrow_cx - img_draw.textbbox((0, 0), msg.label, font=fw)[2] / 2)
            lines = wrap_text(img_draw, msg.label, fw, MAX_LABEL_W)
            draw_backfill_and_label(img_draw, lbl_x, my - 12 - fw.size, lines, fw)


draw_msg_pair(main_msgs)
draw_msg_pair(static_msgs)

# --- Validation ------------------------------------------------------------
def validate():
    errors: list[str] = []
    if not OUTPUT_FILE.parent.exists():
        OUTPUT_FILE.parent.mkdir(parents=True)
    if img.size != (W, H):
        errors.append(f"size mismatch: got {img.size}, expected ({W},{H})")
    # Check every actor label fits
    for idx, (name, sub) in enumerate(ACTORS):
        fb = f_actor
        for ln in [name] + wrap_text(img_draw, sub, f_actor_sub, BOX_W - 8):
            b = img_draw.textbbox((0, 0), ln, font=fb if ln == name else f_actor_sub)
            lx0 = LX[idx] - BOX_W // 2
            lx1 = LX[idx] + BOX_W // 2
            if b[0] < lx0 - 2 or b[2] > lx1 + 2:
                errors.append(f"label out of header box at actor {idx}: {ln!r}")
    # Check no message label is completely outside canvas
    for msg in main_msgs + static_msgs:
        txt = msg.label
        fn = f_msg if msg.kind == SYNC else (f_msg if len(txt) < 30 else f_small)
        b = img_draw.textbbox((0, 0), txt, font=fn)
        if b[2] < 0 or b[0] > W or b[3] < 0 or b[1] > H:
            errors.append(f"label out of bounds: {txt!r} bbox={b}")
    # Count distinct colours (saturation filter); should contain only grayscale
    seen = set()
    for px in img.getdata():
        if sum(abs(c - px[0]) for c in px) > 6:  # approximate grayscale tolerance
            seen.add(px)
    hue_saturation_count = sum(1 for p in seen if max(p) - min(p) > 0)
    if hue_saturation_count > 8:
        errors.append(f"non-grayscale pixels present ({hue_saturation_count} distinct hue values)")
    return errors


errs = validate()
if errs:
    print("[WARN] validation:")
    for e in errs:
        print(f"  - {e}")

# --- Save ------------------------------------------------------------------
img.save(str(OUTPUT_FILE), dpi=DPI, quality=95)
sz = OUTPUT_FILE.stat().st_size
print(f"saved {OUTPUT_FILE}  ({W}x{H}, {sz:,} bytes)")
if sz < 500:
    raise SystemExit("image unexpectedly tiny")
if errs:
    raise SystemExit(1)
