# CHƯƠNG 1. TỔNG QUAN ĐỀ BÀI VÀ PHƯƠNG PHÁP

## 1.1. Mục tiêu bài tập lớn

Bài tập lớn môn Lập trình Web gồm hai phần liên tiếp:

1. **Bài 1**: Dựng hạ tầng máy chủ ảo Linux, cài Docker và Docker Compose, triển khai Nginx Proxy Manager, hai website tĩnh, Node-RED, MariaDB, phpMyAdmin, Portainer. Công bố ra Internet bằng Cloudflare Tunnel với hai tên miền phụ.
2. **Bài 2**: Tạo API điểm thi `/api/diemthi` bằng Node-RED, truy vấn MariaDB (4 bảng), quy đổi điểm hệ 10 sang điểm chữ A/B/C/D/F và điểm hệ 4. Website thứ hai gọi API bằng JavaScript qua đường dẫn tương đối, không lỗi CORS.

## 1.2. Phạm vi và giả định

- Máy ảo Ubuntu 22.04.5 LTS trên VMware Workstation, chế độ mạng NAT.
- Docker Engine 29.10.1 và Compose v5.8.1 từ kho chính thức.
- Tên miền `kh4idev.id.vn` quản lý trên Cloudflare (Zero Trust → Networks → Tunnels).
- Toàn bộ cấu hình lưu trong kho mã nguồn (Infrastructure as Code), không thao tác thủ công trên GUI sau khi dựng.

## 1.3. Kiến trúc tổng quan

```
Internet (HTTPS)
    │
    ▼
Cloudflare Edge (DNS *.kh4idev.id.vn + TLS)
    │
    ├─ web1.kh4idev.id.vn ──► Tunnel web ──►
    │                                    NPM (nginx-proxy-manager)
    │                                    ├─ Host: web1  → web1_app:80
    │                                    └─ Host: web2  → web2_app:80
    │                                                       └─ /api → nodered:1880
    ▼
web2.kh4idev.id.vn ──► Tunnel web2 ──►
```

Hai website được định tuyến theo tên miền. Website thứ hai gửi yêu cầu API qua đường dẫn tương đối `/api/diemthi`; reverse proxy chuyển tiếp yêu cầu đến Node-RED. Cách gọi cùng origin này tránh cấu hình CORS riêng ở trình duyệt.

Tên miền ghi trong cấu hình hiện có: `web1.kh4idev.id.vn` và `web2.kh4idev.id.vn`. Kiểm tra HTTP ngày 01/12/2026 trả về mã 200 cho cả hai tên miền, còn `https://web2.kh4idev.id.vn/api/diemthi` trả JSON `ok=1`, `tong_so_ban_ghi=20`. Hai dịch vụ `cloudflared-web1` và `cloudflared-web2` được khai báo riêng trong Compose; mỗi tunnel gắn route `http://npm:80` và hostname tương ứng (`web1`→tunnel `web`, `web2`→tunnel `web2`).

## 1.4. Phương pháp thực hiện và bố cục báo cáo

| Phần | Nội dung chính | Hồ sơ minh chứng |
|---|---|---|
| Bài 1: giả lập hệ điều hành Linux | Ubuntu 22.04.5 LTS trên VMware Workstation, mạng NAT | Mục 5.1, Hình 5.1 |
| Bài 1: cài Docker Compose | Docker Engine 29.10.1 và Compose v5.8.1 từ kho chính thức | Mục 5.1 |
| Bài 1: dựng dịch vụ bằng Docker Compose | Một tệp compose khai báo chín dịch vụ, năm volume, một mạng | Mục 5.2, Hình 5.2 |
| Bài 1: nginx chạy hai website với hai tên miền | Hai proxy host theo giá trị Host, mỗi host trỏ về một container | Mục 5.3, Hình 5.3 đến 5.5 |
| Bài 1: công bố ra Internet bằng Cloudflare Tunnel | Hai tunnel, mỗi tunnel một route `http://npm:80` | Mục 5.4, Hình 5.6, 5.7 |
| Bài 2: API bằng Node-RED | Luồng `http in` → truy vấn MariaDB → `http response` | Mục 5.5, Hình 5.8 |
| Bài 2: nginx để JS gọi API không lỗi CORS | Custom Location `/api` trỏ về `nodered:1880` | Mục 5.7 |
| Bài 2: mã JavaScript gọi API | Hàm `loadData()` dùng `fetch('/api/diemthi')` và đổ dữ liệu điểm vào bảng | Mục 5.7, Hình 5.5 và 5.8 |

## 1.5. Cấu trúc repository

```text
BTL_Web_K235480106035/
├── README.md
├── bt01_docker-compose/
│   ├── docker-compose.yml
│   ├── .env.example
│   ├── db/
│   ├── nodered/
│   ├── web1_html/
│   └── web2_html/
├── docs/
│   ├── report/                 # Các chương báo cáo chi tiết
│   ├── diagrams/
│   ├── domain/
│   └── huong-dan-chup-anh.md
├── images/                     # Ảnh minh chứng nguyên bản
└── reports/                    # Tệp báo cáo phục vụ in ấn
```