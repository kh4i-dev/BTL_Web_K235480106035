# BÁO CÁO BÀI TẬP LỚN MÔN LẬP TRÌNH WEB

## Thông tin sinh viên

| Nội dung | Thông tin |
|---|---|
| Trường | Trường Đại học Kỹ thuật Công nghiệp |
| Khoa | Khoa Điện tử |
| Bộ môn | Công nghệ thông tin |
| Học phần | Lập trình Web |
| Giảng viên hướng dẫn | Đỗ Duy Cốp |
| Sinh viên thực hiện | Trần Văn Khải |
| Mã số sinh viên | K235480106035 |
| Lớp | 59KMT |
| Hạn nộp | 9h00 ngày 4/12/2026, phòng 410TN |

## Tên đề tài

Xây dựng hạ tầng máy chủ và triển khai hosting đa tên miền; xây dựng API bằng Node-RED và tích hợp với giao diện web.

## Mục lục

1. [Mục tiêu](#1-mục-tiêu)
2. [Yêu cầu và phạm vi thực hiện](#2-yêu-cầu-và-phạm-vi-thực-hiện)
3. [Công nghệ và môi trường](#3-công-nghệ-và-môi-trường)
4. [Kiến trúc hệ thống](#4-kiến-trúc-hệ-thống)
5. [Cấu trúc repository](#5-cấu-trúc-repository)
6. [Cách dựng hệ thống](#6-cách-dựng-hệ-thống)
7. [Minh chứng](#7-minh-chứng)
8. [Tổng kết và bài học kinh nghiệm](#8-tổng-kết-và-bài-học-kinh-nghiệm)
9. [Tiến độ](#9-tiến-độ-theo-hồ-sơ-hiện-có)
10. [Kết luận](#10-kết-luận)

## 1. Mục tiêu

Bài tập gồm hai phần liên kết. Phần thứ nhất thiết lập môi trường Linux ảo hóa, cài Docker và Docker Compose, triển khai các dịch vụ cần thiết và cấu hình hai website hoạt động trên hai tên miền phụ thật. Phần thứ hai xây dựng API bằng Node-RED, định tuyến API qua reverse proxy và gọi API từ JavaScript trên trang web.

## 2. Yêu cầu và phạm vi thực hiện

### Bài 1: Hạ tầng máy chủ và hosting đa tên miền

1. Khởi tạo Linux trên một nền tảng ảo hóa được cho phép.
2. Cài đặt và cấu hình Docker cùng Docker Compose.
3. Dùng Docker Compose triển khai Nginx, Node-RED, MariaDB, phpMyAdmin và Cloudflare Tunnel.
4. Cấu hình máy chủ web phục vụ hai website trên hai tên miền phụ thật, công khai qua Cloudflare Tunnel.

### Bài 2: API và tích hợp giao diện

1. Tạo API trong Node-RED bằng các node nhận HTTP, xử lý dữ liệu và trả HTTP response.
2. Cấu hình reverse proxy để chuyển tiếp yêu cầu API đến Node-RED.
3. Dùng JavaScript gọi API và hiển thị dữ liệu nhận được trên website.

### Yêu cầu báo cáo và nộp bài

Báo cáo được viết bằng Markdown. Ảnh minh chứng được lưu trong thư mục `images/` cùng repository và nhúng bằng đường dẫn tương đối. Ảnh chụp phải là toàn màn hình, hiển thị URL, taskbar và ngày giờ hệ thống; không chỉnh sửa, cắt ghép. Báo cáo phải có mục tổng kết và bài học kinh nghiệm. Mã nguồn, cấu hình, báo cáo và ảnh được đẩy lên repository GitHub ở chế độ Public; bản báo cáo được xuất PDF để in và đóng quyển theo yêu cầu của giảng viên.

## 3. Công nghệ và môi trường

| Thành phần | Công nghệ theo hồ sơ triển khai |
|---|---|
| Hệ điều hành ảo | Ubuntu 22.04.5 LTS trên VMware Workstation |
| Container | Docker Engine và Docker Compose |
| Reverse proxy | Nginx Proxy Manager |
| Website | Nginx phục vụ nội dung tĩnh |
| API | Node-RED |
| Cơ sở dữ liệu | MariaDB |
| Quản trị cơ sở dữ liệu | phpMyAdmin |
| Công bố dịch vụ | Cloudflare Tunnel |
| Giám sát container | Portainer |

## 4. Kiến trúc hệ thống

```text
Trình duyệt
    |
    | HTTPS qua tên miền phụ
    v
Cloudflare Edge
    |
    v
Cloudflare Tunnel
    |
    v
Nginx Proxy Manager
    |-- tên miền website 1 --> web1_app
    `-- tên miền website 2 --> web2_app
                                  `-- /api --> Node-RED --> MariaDB
```

Hai website được định tuyến theo tên miền. Website thứ hai gửi yêu cầu API qua đường dẫn tương đối `/api/tacke`; reverse proxy chuyển tiếp yêu cầu đến Node-RED. Cách gọi cùng origin này tránh cấu hình CORS riêng ở trình duyệt.

Tên miền ghi trong cấu hình hiện có: `web1.kh4idev.id.vn` và `web2.kh4idev.id.vn`. Kiểm tra HTTP hiện tại từ môi trường làm việc trả về mã 530 cho cả hai tên miền và endpoint API. Vì vậy chưa thể xác nhận dịch vụ đang truy cập công khai thành công; cần kiểm tra trạng thái tunnel, hostname và route Cloudflare trên máy ảo, sau đó thử lại trước khi nộp. Hai dịch vụ `cloudflared-web1` và `cloudflared-web2` được khai báo riêng trong Compose; mỗi tunnel cần được đối chiếu với cấu hình hostname tương ứng trên Cloudflare.

## 5. Cấu trúc repository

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
├── bt02_nodered-api/
├── docs/
│   ├── report/                 # Các chương báo cáo chi tiết
│   ├── diagrams/
│   ├── domain/
│   └── huong-dan-chup-anh.md
├── evidence/                   # Nhật ký và kết quả kiểm chứng
├── images/                     # Ảnh minh chứng nguyên bản
└── reports/                    # Tệp báo cáo phục vụ in ấn
```

Tên trên đây là tên đề xuất theo yêu cầu định danh của đề bài. Tên thư mục/repository trên GitHub chỉ được xem là đã đáp ứng sau khi repository thực sự được đổi tên và xác nhận.

## 6. Cách dựng hệ thống

Thực hiện trên máy Linux ảo, trong thư mục `bt01_docker-compose`:

```bash
cp .env.example .env
# Điền token Cloudflare và mật khẩu riêng vào .env; không đưa .env lên GitHub.
docker compose config
docker compose up -d
docker compose ps
```

Các lệnh chạy Compose ở trên cần thực hiện trong thư mục chứa `docker-compose.yml`. Trước khi công khai mã nguồn, kiểm tra `.gitignore`, trạng thái Git và nội dung chuẩn bị đưa lên repository để bảo đảm không có token, mật khẩu hoặc dữ liệu cá nhân nhạy cảm.

## 7. Minh chứng

Các ảnh dưới đây là vị trí minh chứng trong repository. Cần kiểm tra từng ảnh đáp ứng yêu cầu ảnh chụp toàn màn hình nguyên bản trước khi chốt bản nộp.

| Nội dung | Tệp minh chứng |
|---|---|
| Hệ điều hành và môi trường ảo hóa | [`images/01-os-vmware.png`](images/01-os-vmware.png) |
| Phiên bản Docker và Compose | [`images/02-docker-version.png`](images/02-docker-version.png) |
| Trạng thái dịch vụ Compose | [`images/03-docker-services.png`](images/03-docker-services.png) |
| Cấu hình các proxy host | [`images/04-npm-proxy-hosts.png`](images/04-npm-proxy-hosts.png) |
| Cấu hình định tuyến API | [`images/05-npm-web2-location.png`](images/05-npm-web2-location.png) |
| Tên miền và Cloudflare Tunnel | [`images/06-cloudflare-hostnames.png`](images/06-cloudflare-hostnames.png), [`images/13-cloudflare-tunnels.png`](images/13-cloudflare-tunnels.png) |
| Luồng Node-RED | [`images/17-nodered-flow-mariadb.png`](images/17-nodered-flow-mariadb.png) |
| Website 1 | [`images/08-web1.png`](images/08-web1.png) |
| Website 2 trước khi gọi API | [`images/19-web2-truoc-khi-goi-api.png`](images/19-web2-truoc-khi-goi-api.png) |
| Website 2 sau khi gọi API | [`images/20-web2-api-mariadb.png`](images/20-web2-api-mariadb.png) |
| Phản hồi API | [`images/18-api-json-mariadb.png`](images/18-api-json-mariadb.png) |
| Cơ sở dữ liệu và quản trị dịch vụ | [`images/11-phpmyadmin.png`](images/11-phpmyadmin.png), [`images/12-portainer.png`](images/12-portainer.png) |

Nhật ký kiểm chứng được lưu tại [`evidence/`](evidence/). Báo cáo theo chương nằm trong [`docs/report/`](docs/report/); cần đọc cùng các tệp này khi rà soát nội dung bản PDF.

## 8. Tổng kết và bài học kinh nghiệm

Bài tập kết hợp kiến thức về Linux, Docker Compose, reverse proxy, tên miền, Cloudflare Tunnel, API, JavaScript và cơ sở dữ liệu thành một hệ thống có thể kiểm tra theo từng lớp. Quá trình kiểm chứng nên đi từ trạng thái dịch vụ, định tuyến tên miền, phản hồi API đến dữ liệu gốc trong MariaDB; không nên kết luận hệ thống hoạt động chỉ dựa trên việc container đã khởi động.

Khi cấu hình reverse proxy, địa chỉ đích phải là tên dịch vụ có thể phân giải trong mạng Docker, đồng thời đường dẫn API phải được chuyển tiếp đúng như Node-RED khai báo. Dùng đường dẫn tương đối từ website giúp yêu cầu API cùng origin. Khi báo cáo lỗi, cần ghi triệu chứng, nguyên nhân, cách khắc phục và kết quả kiểm tra lại để thể hiện rõ quá trình thực hiện.

Thông tin bí mật phải được tách khỏi mã nguồn công khai. Repository chỉ nên chứa `.env.example`; tệp `.env` thật, token Cloudflare và mật khẩu không được commit. Ảnh minh chứng phải được chụp đúng yêu cầu và giữ nguyên bản để người chấm có thể đối chiếu trực tiếp.

## 9. Tiến độ theo hồ sơ hiện có

- [x] Môi trường Ubuntu trên VMware và Docker/Compose được ghi nhận trong báo cáo chi tiết.
- [x] Cấu hình Compose cho các dịch vụ được lưu trong repository.
- [x] Hai website, reverse proxy và cấu hình Cloudflare Tunnel được ghi nhận.
- [x] Luồng Node-RED, truy vấn MariaDB và phần JavaScript gọi API có trong hồ sơ.
- [ ] Xử lý lỗi HTTP 530 hiện ghi nhận khi kiểm tra hai tên miền và endpoint API; xác nhận lại truy cập công khai.
- [ ] Rà soát toàn bộ ảnh theo tiêu chuẩn full-screen, không chỉnh sửa/cắt ghép.
- [ ] Xác nhận repository GitHub Public, tên repository/thư mục đúng quy cách và không có bí mật.
- [ ] Xuất PDF cuối, kiểm tra bố cục và chuẩn bị bản in đóng quyển.

## 10. Kết luận

Hồ sơ hiện có mô tả một hệ thống đa dịch vụ gồm hai website, reverse proxy, Cloudflare Tunnel, API Node-RED và MariaDB. Các hạng mục còn đánh dấu chưa hoàn thành phải được kiểm chứng và bổ sung bằng chứng thực tế trước khi kết luận bản nộp đáp ứng đầy đủ yêu cầu của giảng viên.

---

Báo cáo được thực hiện bởi Trần Văn Khải, mã số sinh viên K235480106035.
