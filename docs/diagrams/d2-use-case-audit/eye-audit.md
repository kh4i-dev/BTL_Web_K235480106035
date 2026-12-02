# Soi bang mat — d2_use-case-tong-quan

> Sinh boi `eye_audit.py`. **Script KHONG phan quyet PASS/FAIL** — no chi liet ke UNG VIEN
> va cat anh phong to. Cong nghiem thu van la: **mo anh, tu nhin, tu tra loi**.

- Nguon: `C:\Users\My PC\Documents\GitHub\BAITAP_LTW\docs\diagrams\vectors\d2_use-case-tong-quan.svg`
- Khung: 1600 x 900 (ty le 1.78:1)
- Do luong: 9 node ellipse · 16 nhan · 17 duong noi · 0 actor · 1 khung boundary
- Ung vien: **HIGH=18** · MEDIUM=16 · LOW=4 · INFO=0

## 0. BAT BUOC DIEN SAU KHI NHIN ANH

Mo `overlay.png` (co luoi) va tung file trong `crops/`, roi dien bang duoi.

| # | Ma | Zoom can xem | Mat thay gi (nguyen van) | That / Bao oan | Da sua? |
|---|---|---|---|---|---|
| 1 | L-INSIDE | `crops/F01-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 2 | L-INSIDE | `crops/F02-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 3 | L-INSIDE | `crops/F03-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 4 | L-INSIDE | `crops/F04-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 5 | L-INSIDE | `crops/F05-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 6 | L-INSIDE | `crops/F06-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 7 | L-INSIDE | `crops/F07-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 8 | L-INSIDE | `crops/F08-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 9 | L-INSIDE | `crops/F09-L_INSIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 10 | L-TEXT | `crops/F10-L_TEXT.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 11 | L-TEXT | `crops/F11-L_TEXT.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 12 | L-TEXT | `crops/F12-L_TEXT.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 13 | T-COLLIDE | `crops/F13-T_COLLIDE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 14 | N-OVERLAP | `crops/F14-N_OVERLAP.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 15 | N-OVERLAP | `crops/F15-N_OVERLAP.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 16 | N-OVERLAP | `crops/F16-N_OVERLAP.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 17 | N-OVERLAP | `crops/F17-N_OVERLAP.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 18 | N-OVERLAP | `crops/F18-N_OVERLAP.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 19 | N-UNALIGN | `crops/F19-N_UNALIGN.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 20 | G-GAP | `crops/F20-G_GAP.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 21 | C-FAN | `crops/F21-C_FAN.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 22 | C-DANGLE | `crops/F22-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 23 | C-DANGLE | `crops/F23-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 24 | C-DANGLE | `crops/F24-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 25 | C-DANGLE | `crops/F25-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 26 | C-DANGLE | `crops/F26-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 27 | C-DANGLE | `crops/F27-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 28 | C-DANGLE | `crops/F28-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 29 | C-DANGLE | `crops/F29-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 30 | C-DANGLE | `crops/F30-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 31 | C-DANGLE | `crops/F31-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 32 | C-DANGLE | `crops/F32-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 33 | C-DANGLE | `crops/F33-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 34 | C-DANGLE | `crops/F34-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 35 | C-DANGLE | `crops/F35-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 36 | C-DANGLE | `crops/F36-C_DANGLE.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 37 | S-FONT | `crops/F37-S_FONT.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |
| 38 | S-BOUNDARY | `crops/F38-S_BOUNDARY.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |

Bang chung toi thieu de duoc coi la **DA SOI**: doc nguyen van >= 3 nhan + vi tri
(vd "ellipse 'Rút tiền' o cot giua, hang 8"), va tra loi du 3 cau **de? deu? de nhin?**

## 1. Ung vien MUC DO CAO — uu tien soi truoc

- **L-INSIDE** — Duong #13 (lien) xuyen QUA LONG ellipse 'Cấu hình Nginx Proxy & tên miền'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #13 (lien) xuyen QUA LONG ellipse 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #13 (lien) xuyen QUA LONG ellipse 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #14 (lien) xuyen QUA LONG ellipse 'Cấu hình Nginx Proxy & tên miền'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #15 (lien) xuyen QUA LONG ellipse 'Cấu hình Nginx Proxy & tên miền'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #15 (lien) xuyen QUA LONG ellipse 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #15 (lien) xuyen QUA LONG ellipse 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #16 (lien) xuyen QUA LONG ellipse 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-INSIDE** — Duong #16 (lien) xuyen QUA LONG ellipse 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: DI CHUYEN node (doi row/lane) cho 2 dau gan nhau; KHONG be ngoat hay keo vong.
- **L-TEXT** — Duong #14 cat ngang chu 'Cấu hình Nginx Proxy & tên miền' (khong co nen che)
  - Goi y sua: Doi vi tri node/neo cho duong tranh chu, hoac them nen trang cho nhan.
- **L-TEXT** — Duong #16 cat ngang chu 'Bảo mật DNS qua CloudFlare Tunnel' (khong co nen che)
  - Goi y sua: Doi vi tri node/neo cho duong tranh chu, hoac them nen trang cho nhan.
- **L-TEXT** — Duong #16 cat ngang chu 'Thiết kế luồng API Node-Red' (khong co nen che)
  - Goi y sua: Doi vi tri node/neo cho duong tranh chu, hoac them nen trang cho nhan.
- **T-COLLIDE** — Chu 'Bảo mật DNS qua CloudFlare Tunnel' va 'Thiết kế luồng API Node-Red' chong nhau (100% dien tich nho hon)
  - Goi y sua: Day 2 nhan ra xa; kiem lai toa do dat nhan.
- **N-OVERLAP** — Hai ellipse chong nhau: 'Gọi API bảng điểm (REST endpoint)' vs 'Giám sát container Docker logs'
  - Goi y sua: Tang khoang cach hang/cot.
- **N-OVERLAP** — Hai ellipse chong nhau: 'Cấu hình Nginx Proxy & tên miền' vs 'Giám sát container Docker logs'
  - Goi y sua: Tang khoang cach hang/cot.
- **N-OVERLAP** — Hai ellipse chong nhau: 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …' vs 'Quản trị dữ liệu MySQL backup'
  - Goi y sua: Tang khoang cach hang/cot.
- **N-OVERLAP** — Hai ellipse chong nhau: 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …' vs 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: Tang khoang cach hang/cot.
- **N-OVERLAP** — Hai ellipse chong nhau: 'Quản trị dữ liệu MySQL backup' vs 'Bảo mật DNS qua CloudFlare Tunnel Thiết kế …'
  - Goi y sua: Tang khoang cach hang/cot.

## 2. Ung vien MUC DO TRUNG BINH

- **C-DANGLE** — Duong #0 co dau LO LUNG tai (100,310) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #0 co cuoi LO LUNG tai (100,450) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #1 co dau LO LUNG tai (84,318) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #2 co dau LO LUNG tai (100,482) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #2 co cuoi LO LUNG tai (65,550) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #3 co dau LO LUNG tai (100,482) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #3 co cuoi LO LUNG tai (135,550) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #4 co dau LO LUNG tai (1500,310) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #4 co cuoi LO LUNG tai (1500,450) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #5 co dau LO LUNG tai (1484,318) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #5 co cuoi LO LUNG tai (1516,318) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #6 co dau LO LUNG tai (1500,482) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #6 co cuoi LO LUNG tai (1465,550) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #7 co dau LO LUNG tai (1500,482) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **C-DANGLE** — Duong #7 co cuoi LO LUNG tai (1535,550) — khong cham node/actor/nhan nao
  - Goi y sua: Keo neo dung vao bien node/actor; kiem lai toa do.
- **S-BOUNDARY** — Ellipse 'Đăng nhập / Đăng ký tài khoản' TRAN ra ngoai khung system boundary
  - Goi y sua: Thu nho ban kinh ellipse hoac nong khung boundary.

## 3. Ung vien MUC DO THAP

- **N-UNALIGN** — Mot cot 3 ellipse LECH TRUC: do lech chuan tam cot = 4.7px (nguong 4.0)
  - Goi y sua: Can lai truc NEU LECH VO Y trong cung cum; lech co chu dich giua cac cum (stagger, SKILL §3.2b) thi ghi BAO-OAN voi ly do nhom.
- **G-GAP** — Buoc cot khong deu: [160, 0] (buoc nho nhat 160px, [0] khong la boi so) — phan xu: khoang rong GIUA CAC CUM co chu dich thi bao oan, lech vo y trong cung cum thi sua
  - Goi y sua: Nhip TRONG cum = 160px cho cac node cung cum (giua cac cum duoc rong hon ~2x — SKILL §3.2b); kiem tra chu dich nhom truoc khi sua.
- **C-FAN** — 6 duong xuat phat gan mot diem (ban kinh 28px tai (1500,310)) va gan SONG SONG (goc lech nho nhat giua 2 duong ke = 0.9 deg < 8) — 'QUAT GA/TUONG DAY' (SKILL §3.2b)
  - Goi y sua: Dan deu muc tieu tren CUNG quanh actor (goc giua 2 duong ke >= ~15 deg, dung make_drawio.py) hoac xep theo cum; xep muc tieu thanh cot doc se sinh tuong day. Neu la 'goc chung' co chu dich thi ghi BAO-OAN voi ly do.
- **S-FONT** — 13/16 nhan co >1 ho font tron lan trong 1 nhan (vd 'Sơ đồ Use Case tổng quan': ['Noto Serif Regular', 'Times']). Thuong do dau tieng Viet roi sang font du phong cua trinh render.
  - Goi y sua: Nhung font phu day du dau tieng Viet (Arial Unicode / DejaVu Sans) de 1 font duy nhat; kiem lai bang Chrome/LibreOffice chu khong chi viewer nay.

## 4. Ghi chu thiet ke (KHONG phai loi)

_(khong co)_


## 5. Ket luan

```text
Da mo overlay.png?            YES/NO
Da mo TAT CA crops/?          YES/NO   (neu NO thi moi ket luan deu KHONG hop le)
De?        <doc nguyen van >=3 nhan + vi tri>
Deu?       <khoang cach / can chinh / do lech>
De nhin?   <lan theo duoc duong khong? co vong xa khong?>
Ket luan:  PASS / BLOCKED-Visual   (CAM ghi PASS khi chua dien muc 0)
```

Overlay luoi: `overlay.png`
