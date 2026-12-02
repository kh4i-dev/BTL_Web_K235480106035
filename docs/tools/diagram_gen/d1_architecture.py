"""Sinh sơ đồ kiến trúc tổng thể (D1) cho báo cáo - trắng đen, toạ độ cứng.

Không auto-layout: mọi khối dùng hằng số toạ độ bên dưới.
Vẽ ở 2x rồi hạ mẫu (LANCZOS) để nét và chữ mượt, lưu PNG 300 DPI.

Chạy:  python docs/tools/diagram_gen/d1_architecture.py
Ra:    docs/images/diagrams/d1_kien-truc-tong-the.png
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- hằng số
W, H = 3200, 1800          # 16:9, đủ rộng cho khổ ngang báo cáo
SS = 2                     # supersampling
DPI = 300
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

FONT_REG = "C:/Windows/Fonts/times.ttf"
FONT_BOLD = "C:/Windows/Fonts/timesbd.ttf"

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs" / "images" / "diagrams" / "d1_kien-truc-tong-the.png"

# khối: (x1, y1, x2, y2)
BOXES = {
    "internet":   (90, 750, 330, 990),
    "cloudflare": (500, 640, 860, 1140),
    "cf1":        (950, 450, 1360, 690),
    "cf2":        (950, 830, 1360, 1070),
    "npm":        (1480, 690, 1880, 1110),
    "web1":       (2020, 330, 2420, 570),
    "web2":       (2020, 630, 2420, 870),
    "nodered":    (2020, 950, 2420, 1190),
    "mariadb":    (2610, 950, 3010, 1190),
    "phpmyadmin": (2610, 1260, 3010, 1470),
    "portainer":  (1480, 1260, 1880, 1470),
}

TITLE_SIZE = 48
CAP_SIZE = 32
MINI_SIZE = 28


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def fit(text: str, max_w: float, size: int, bold: bool) -> int:
    """Thu nhỏ cỡ chữ cho vừa bề rộng khối (chỉ chỉnh font, không chỉnh vị trí)."""
    while size > 18 and font(size, bold).getlength(text) > max_w:
        size -= 1
    return size


class Canvas:
    def __init__(self) -> None:
        self.img = Image.new("RGB", (W * SS, H * SS), WHITE)
        self.d = ImageDraw.Draw(self.img)

    # -- nguyên thuỷ -------------------------------------------------
    def box(self, key: str, radius: int = 18, width: int = 4) -> None:
        x1, y1, x2, y2 = BOXES[key]
        self.d.rounded_rectangle(
            (x1 * SS, y1 * SS, x2 * SS, y2 * SS),
            radius=radius * SS, outline=BLACK, width=width * SS, fill=WHITE,
        )

    def line(self, p1, p2, width: int = 4, dash: int = 0) -> None:
        x1, y1 = p1
        x2, y2 = p2
        if not dash:
            self.d.line((x1 * SS, y1 * SS, x2 * SS, y2 * SS), fill=BLACK, width=width * SS)
            return
        total = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        if total == 0:
            return
        ux, uy = (x2 - x1) / total, (y2 - y1) / total
        pos = 0.0
        while pos < total:
            end = min(pos + dash, total)
            self.d.line(
                ((x1 + ux * pos) * SS, (y1 + uy * pos) * SS,
                 (x1 + ux * end) * SS, (y1 + uy * end) * SS),
                fill=BLACK, width=width * SS,
            )
            pos = end + dash * 0.65

    def arrow(self, p1, p2, width: int = 4, head: int = 26, dash: int = 0) -> None:
        x1, y1 = p1
        x2, y2 = p2
        total = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        ux, uy = (x2 - x1) / total, (y2 - y1) / total
        bx, by = x2 - ux * head, y2 - uy * head      # đáy đầu mũi tên
        self.line((x1, y1), (bx, by), width=width, dash=dash)
        hw = head * 0.46
        self.d.polygon(
            [(x2 * SS, y2 * SS),
             ((bx - uy * hw) * SS, (by + ux * hw) * SS),
             ((bx + uy * hw) * SS, (by - ux * hw) * SS)],
            fill=BLACK,
        )

    def text(self, xy, s: str, size: int, bold: bool = False, anchor: str = "mm") -> None:
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=font(size * SS, bold),
                    fill=BLACK, anchor=anchor)

    def label(self, xy, s: str, size: int = MINI_SIZE, anchor: str = "mm") -> None:
        """Nhãn nhỏ, nền trắng để không bị nét vẽ cắt qua chữ."""
        f = font(size * SS)
        x, y = xy[0] * SS, xy[1] * SS
        bb = self.d.textbbox((x, y), s, font=f, anchor=anchor)
        pad = 6 * SS
        self.d.rectangle((bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad), fill=WHITE)
        self.d.text((x, y), s, font=f, fill=BLACK, anchor=anchor)

    # -- khối dịch vụ ------------------------------------------------
    def service(self, key: str, title: str, caps: tuple[str, ...] = ()) -> None:
        self.box(key)
        x1, y1, x2, y2 = BOXES[key]
        cx = (x1 + x2) / 2
        inner = (x2 - x1) - 44
        t_size = fit(title, inner, TITLE_SIZE, True)
        block_h = t_size + len(caps) * (CAP_SIZE + 10)
        top = (y1 + y2) / 2 - block_h / 2 + t_size / 2
        self.text((cx, top), title, t_size, bold=True)
        for i, cap in enumerate(caps):
            c_size = fit(cap, inner, CAP_SIZE, False)
            self.text((cx, top + t_size / 2 + 26 + i * (CAP_SIZE + 10)), cap, c_size)


def main() -> Path:
    c = Canvas()

    # ---- khối ------------------------------------------------------
    c.service("internet", "Internet", ("Người dùng", "trình duyệt"))
    c.service("cloudflare", "Cloudflare", ("Edge · DNS", "Tunnel công khai", "TLS · CDN"))
    c.service("cf1", "cloudflared-web1", ("tunnel web1.kh4idev.id.vn",))
    c.service("cf2", "cloudflared-web2", ("tunnel web2.kh4idev.id.vn",))
    c.service("npm", "npm", ("Nginx Proxy Manager", "định tuyến theo Host", ":80 · :443 · :81"))
    c.service("web1", "web1_app", ("nginx:alpine", "website tĩnh"))
    c.service("web2", "web2_app", ("nginx:alpine", "website + gọi API"))
    c.service("nodered", "nodered", ("Node-RED · :1880", "API backend"))
    c.service("mariadb", "mariadb", ("MariaDB 10.11", "CSDL · :3306"))
    c.service("phpmyadmin", "phpmyadmin", ("quản trị CSDL",))
    c.service("portainer", "portainer", ("giám sát · :9000",))

    # ---- luồng yêu cầu ---------------------------------------------
    c.arrow((330, 870), (500, 870))                        # Internet -> Cloudflare
    c.label((415, 828), "HTTPS", size=26)

    c.arrow((860, 720), (950, 570))                        # Cloudflare -> tunnel 1
    c.arrow((860, 1040), (950, 950))                       # Cloudflare -> tunnel 2

    c.arrow((1360, 570), (1480, 800))                      # tunnel 1 -> npm
    c.arrow((1360, 950), (1480, 990))                      # tunnel 2 -> npm

    c.arrow((1880, 780), (2020, 450))                      # npm -> web1
    c.arrow((1880, 880), (2020, 750))                      # npm -> web2
    c.arrow((1880, 1050), (2020, 1070))                    # npm -> nodered
    c.label((1952, 1012), "/api")

    c.arrow((2220, 870), (2220, 950))                      # web2 -> nodered
    c.label((2242, 908), "fetch /api", anchor="lm")

    c.arrow((2420, 1045), (2610, 1045))                    # nodered -> mariadb
    c.label((2515, 1000), "SQL :3306", size=26)

    c.arrow((2810, 1260), (2810, 1190))                    # phpmyadmin -> mariadb
    c.label((2832, 1225), "quản trị", anchor="lm")

    # Portainer giám sát host qua docker.sock (nét đứt)
    c.arrow((1680, 1260), (1680, 1110), dash=16)
    c.label((1700, 1185), "docker.sock", anchor="lm")

    # ---- lưu -------------------------------------------------------
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = c.img.resize((W, H), Image.LANCZOS)
    img.save(OUT, "PNG", dpi=(DPI, DPI), optimize=True)
    return OUT


if __name__ == "__main__":
    path = main()
    size = path.stat().st_size
    with Image.open(path) as im:
        print(f"file:  {path}")
        print(f"size:  {im.size[0]}x{im.size[1]} px @ {im.info.get('dpi')}")
        print(f"bytes: {size}")
