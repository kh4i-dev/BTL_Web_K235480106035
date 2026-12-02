# Soi bang mat — d2_use-case-tong-quan

> Sinh boi `eye_audit.py`. **Script KHONG phan quyet PASS/FAIL** — no chi liet ke UNG VIEN
> va cat anh phong to. Cong nghiem thu van la: **mo anh, tu nhin, tu tra loi**.

- Nguon: `docs/diagrams/vectors/d2_use-case-tong-quan.svg`
- Khung: 1600 x 900 (ty le 1.78:1)
- Do luong: 9 node ellipse · 16 nhan · 9 duong noi · 2 actor · 1 khung boundary
- Ung vien: **HIGH=0** · MEDIUM=0 · LOW=1 · INFO=0

## 0. BAT BUOC DIEN SAU KHI NHIN ANH

Mo `overlay.png` (co luoi) va tung file trong `crops/`, roi dien bang duoi.

| # | Ma | Zoom can xem | Mat thay gi (nguyen van) | That / Bao oan | Da sua? |
|---|---|---|---|---|---|
| 1 | S-FONT | `crops/F01-S_FONT.png` | _(dien)_ | _(That/Bao oan)_ | _(co/khong)_ |

Bang chung toi thieu de duoc coi la **DA SOI**: doc nguyen van >= 3 nhan + vi tri
(vd "ellipse 'Rút tiền' o cot giua, hang 8"), va tra loi du 3 cau **de? deu? de nhin?**

## 1. Ung vien MUC DO CAO — uu tien soi truoc

_(khong co)_


## 2. Ung vien MUC DO TRUNG BINH

_(khong co)_


## 3. Ung vien MUC DO THAP

- **S-FONT** — 14/16 nhan co >1 ho font tron lan trong 1 nhan (vd 'Sơ đồ Use Case tổng quan': ['Noto Serif Regular', 'Times']). Thuong do dau tieng Viet roi sang font du phong cua trinh render.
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
