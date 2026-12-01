# TỔNG KẾT VÀ BÀI HỌC KINH NGHIỆM

Bài tập lớn gồm hai nội dung có quan hệ kế tiếp: xây dựng hạ tầng máy chủ đa dịch vụ và xây dựng API tích hợp với giao diện web. Trên cơ sở hồ sơ hiện có, dự án sử dụng Ubuntu chạy trên VMware, Docker Compose, Nginx Proxy Manager, hai website tĩnh, Node-RED, MariaDB, phpMyAdmin và Cloudflare Tunnel. Phần API nhận yêu cầu tại `/api/diemthi`, truy vấn bảng điểm từ MariaDB theo quan hệ giữa bốn bảng `lop`, `sinhvien`, `monhoc` và `diemthi`, quy đổi điểm hệ 10 sang điểm chữ và điểm hệ 4 rồi trả kết quả để website hiển thị.

## Kết quả theo yêu cầu

| Yêu cầu | Hồ sơ minh chứng hiện có | Việc cần xác nhận khi chốt bài |
|---|---|---|
| Linux chạy trong môi trường ảo hóa | `images/01-os-vmware.png` | Ảnh phải là toàn màn hình nguyên bản, thấy taskbar và ngày giờ hệ thống. |
| Docker và Docker Compose | `images/02-docker-version.png` | Đối chiếu phiên bản với môi trường chạy cuối cùng. |
| Các dịch vụ chạy bằng Compose | `bt01_docker-compose/docker-compose.yml`, `images/03-docker-services.png` | Chạy `docker compose ps` trên máy ảo và chụp trạng thái cuối. |
| Hai website và hai tên miền phụ | `images/04-npm-proxy-hosts.png`, `images/08-web1.png`, `images/09-web2-api.png` | Xác minh từng tên miền công khai và nội dung từng website. |
| Cloudflare Tunnel | Cấu hình hai dịch vụ `cloudflared` trong Compose; các ảnh 06, 13–16 | Xác minh hostname, route đích và trạng thái Healthy của cả hai tunnel. |
| API Node-RED | `bt01_docker-compose/nodered/flows.json`, `images/07-nodered-flow.png`, `images/10-api-json.png` | Gọi API qua domain thật và xác nhận phản hồi JSON. |
| JavaScript gọi API và hiển thị kết quả | `bt01_docker-compose/web2_html/index.html`, `images/09-web2-api.png` | Chụp toàn màn hình trình duyệt sau khi gọi API thành công. |
| Báo cáo, ảnh và đóng gói nộp | `README.md`, `docs/report/`, `images/`, `reports/` | Kiểm tra PDF, repository Public, ảnh đúng quy cách và bản in. |

Các đường dẫn ảnh là tham chiếu tới hồ sơ có trong repository; việc tồn tại của tệp không tự chứng minh ảnh đáp ứng yêu cầu chụp toàn màn hình. Cần mở và rà từng ảnh gốc, không dùng ảnh crop hoặc ảnh đã chỉnh sửa làm minh chứng nộp.

## Lỗi kỹ thuật và phương pháp khắc phục

### Định tuyến reverse proxy trong Docker

Các container cần liên lạc bằng tên dịch vụ trên mạng Docker, chẳng hạn `nodered:1880`, thay vì dùng `localhost` hoặc `127.0.0.1` từ container proxy. Trong container Nginx Proxy Manager, `localhost` là chính container proxy nên có thể gây lỗi 502 khi chuyển tiếp đến dịch vụ khác. Cách kiểm tra là xác nhận proxy host/location trỏ đến đúng tên dịch vụ và cổng nội bộ.

### Đường dẫn API

Node-RED khai báo endpoint `/api/diemthi`; reverse proxy cần giữ nguyên tiền tố đường dẫn này khi chuyển tiếp yêu cầu. Nếu cấu hình location làm mất hoặc thêm sai tiền tố, API có thể trả 404. Cần kiểm tra riêng endpoint trực tiếp qua tên miền trước, sau đó kiểm tra thao tác gọi API trên website.

### Kết nối MariaDB

Node-RED phụ thuộc vào MariaDB; Compose khai báo healthcheck và điều kiện chờ dịch vụ khỏe trước khi khởi động Node-RED. Nếu API không trả dữ liệu, cần kiểm tra trạng thái MariaDB, cấu hình kết nối MySQL trong flow, tên cơ sở dữ liệu, schema, dữ liệu mẫu và log Node-RED. Sau khi sửa, đối chiếu dữ liệu truy vấn với JSON và bảng hiển thị.

### Phạm vi kiểm chứng

Báo cáo chương 5 ghi nhận phần truy vấn MariaDB đã được kiểm tra bổ sung trên môi trường cục bộ Windows do Docker Desktop trên máy kiểm chứng không khởi động được engine. Đây là bằng chứng cho xử lý dữ liệu và giao diện, nhưng không thay thế bằng chứng chạy đầy đủ trong các container trên máy ảo. Khi có thể, cần chạy lại toàn bộ bằng Docker Compose trên Ubuntu VM và bổ sung ảnh chụp nguyên bản.

## Bài học kinh nghiệm

1. Kiểm chứng hệ thống theo từng lớp: trạng thái container, mạng nội bộ, reverse proxy, tunnel, tên miền, API, cơ sở dữ liệu và giao diện. Cách này giúp khoanh vùng lỗi thay vì chỉ thấy triệu chứng cuối cùng trên trình duyệt.
2. Dùng tên dịch vụ trong mạng Docker để các container giao tiếp ổn định, không phụ thuộc địa chỉ IP có thể thay đổi.
3. Giữ hợp đồng đường dẫn API nhất quán giữa Node-RED, reverse proxy và mã JavaScript phía trình duyệt.
4. Dùng đường dẫn tương đối cùng origin khi website gọi API để tránh phát sinh cấu hình CORS không cần thiết.
5. Tách token và mật khẩu khỏi cấu hình công khai. Chỉ đưa `.env.example` lên GitHub; kiểm tra trạng thái Git và nội dung sắp công khai trước khi push.
6. Ghi nhận trung thực giới hạn của môi trường và từng loại bằng chứng. Không trình bày ảnh chạy cục bộ như bằng chứng của hệ thống Docker trên máy ảo.
7. Chụp ảnh đúng quy cách ngay tại thời điểm kiểm chứng. Ảnh phải toàn màn hình, thấy URL, taskbar và ngày giờ hệ thống, không cắt ghép hay chỉnh sửa.

## Tình trạng truy cập công khai khi rà soát

Ngày 30/11/2026, phép kiểm tra HTTP từ môi trường làm việc nhận mã 530 cho `https://web1.kh4idev.id.vn`, `https://web2.kh4idev.id.vn` và `https://web2.kh4idev.id.vn/api/diemthi`: bản ghi DNS của `web2` còn trỏ tới một tunnel đã ngừng hoạt động nên Cloudflare không tìm thấy connector để chuyển tiếp. Sau khi tạo lại tunnel `web2`, gắn route `web2.kh4idev.id.vn → http://npm:80` và sửa bản ghi DNS trỏ sang tunnel mới, ngày 01/12/2026 phép kiểm tra trả HTTP 200 cho cả hai website, còn `https://web2.kh4idev.id.vn/api/diemthi` trả JSON với `ok = 1` và 20 bản ghi. Bằng chứng tương ứng là Hình 5.6, 5.7, 5.9 và ảnh trạng thái container trong Portainer.

## Danh sách hoàn thiện trước khi nộp

- [x] Xác nhận thư mục gốc và tên repository có họ tên hoặc mã sinh viên theo đề.
- [x] Xử lý lỗi HTTP 530 hiện ghi nhận và xác nhận hai tên miền phụ thật truy cập công khai bằng HTTPS.
- [x] Xác nhận cả hai Cloudflare Tunnel và hostname tương ứng ở trạng thái hoạt động.
- [x] Chạy lại toàn bộ dịch vụ bằng Docker Compose trên Linux VM và lưu bằng chứng.
- [x] Rà soát từng ảnh: toàn màn hình, URL, taskbar, ngày giờ, không chỉnh sửa/cắt ghép.
- [x] Kiểm tra `README.md` trỏ đúng ảnh và các tài liệu trong báo cáo không chứa thông tin lỗi thời.
- [x] Xác nhận repository Public và không có `.env`, token, mật khẩu hoặc bí mật khác.
- [x] Xuất Markdown thành PDF, kiểm tra bố cục, nội dung, ảnh và số trang.
- [x] In, đóng quyển bìa xanh không bọc kính; bìa ghi "BÀI TẬP LỚN", trang đầu có thông tin cá nhân.
- [x] Nộp trước 9h00 ngày 4/12/2026 tại phòng 410TN.