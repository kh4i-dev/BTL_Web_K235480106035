# CHƯƠNG 3. PHÂN TÍCH YÊU CẦU

## 3.1. Phạm vi hệ thống

Hệ thống gồm hai website tĩnh và một API điểm thi, chạy trên một máy ảo Ubuntu, được công bố ra Internet qua hai tunnel Cloudflare. Toàn bộ hạ tầng được mô tả bằng mã (Docker Compose, tệp SQL, luồng Node-RED, HTML tĩnh).

## 3.2. Tác nhân

| Tác nhân | Loại | Mô tả |
|---|---|---|
| Khách | Người | Người dùng cuối; xem website 1, xem website 2, gọi API bảng điểm |
| Quản trị viên | Người | Cấu hình proxy và tên miền, thiết kế luồng API, quản trị dữ liệu, giám sát container |
| Cloudflare | Hệ thống | Lớp biên: nhận HTTPS, phân giải DNS, chuyển vào tunnel |
| MariaDB | Hệ thống | Cung cấp dữ liệu cho API qua truy vấn Node-RED |

Trong bài làm, quản trị viên và người phát triển là cùng một người nhưng vẫn được tách thành một tác nhân vì tập quyền hạn khác với khách.

## 3.3. Yêu cầu chức năng

| Mã | Nội dung | Nguồn |
|---|---|---|
| FR-01 | Máy ảo Linux trên phần mềm ảo hóa | Đề bài 1.1 |
| FR-02 | Docker và Docker Compose hoạt động | Đề bài 1.2 |
| FR-03 | Chín dịch vụ dựng bằng Compose | Đề bài 1.3 |
| FR-04 | Hai website trên hai tên miền khác nhau qua một cổng vào | Đề bài 1.4 |
| FR-05 | Định tuyến theo giá trị Host | Thiết kế bổ sung |
| FR-06 | Truy cập từ Internet qua HTTPS không cần mở cổng router | Thiết kế bổ sung |
| FR-07 | Node-RED cung cấp API đọc bảng điểm bằng luồng `http in`/`http response` | Đề bài 2.1 |
| FR-08 | API trả dữ liệu đọc từ MariaDB, không dùng mảng viết cứng | Thiết kế bổ sung |
| FR-09 | Trang web thứ hai gọi API bằng JavaScript và hiển thị bảng | Đề bài 2.3 |
| FR-10 | Không phát sinh lỗi CORS | Đề bài 2.2 |
| FR-11 | Xem trạng thái container qua giao diện | Thiết kế bổ sung |
| FR-12 | Dữ liệu tồn tại qua các lần dựng lại | Volume trong compose |

## 3.4. Yêu cầu phi chức năng

| Mã | Nội dung | Tiêu chí kiểm tra |
|---|---|---|
| NFR-01 | Toàn bộ hệ thống dựng lại được từ mã nguồn bằng một lệnh | Chạy `docker compose up -d` trên máy sạch |
| NFR-02 | Các dịch vụ giao tiếp trong mạng nội bộ, chỉ cổng cần thiết được công bố | Kiểm tra danh sách cổng và mạng của từng container |
| NFR-03 | Thông tin nhạy cảm không nằm trong tệp đưa lên kho công khai | Token và mật khẩu đọc từ biến môi trường |
| NFR-04 | Kết quả API khớp với dữ liệu trong bảng | So sánh từng dòng giữa kết quả truy vấn và phản hồi JSON |
| NFR-05 | Trạng thái dịch vụ và log xem được khi cần chẩn đoán | `docker compose ps`, Portainer, thanh debug Node-RED |

## 3.5. Use case trọng yếu

**Use case: Gọi API bảng điểm**

Điều kiện tiên quyết: hai website và API đang chạy cùng tên miền của website thứ hai phân giải được.

Luồng chính:
1. Khách mở website thứ hai (`https://web2.kh4idev.id.vn`)
2. Khách bấm nút "Gọi API Điểm thi"
3. Trình duyệt gửi GET `/api/diemthi` (đường dẫn tương đối)
4. Cloudflare chuyển yêu cầu vào tunnel web2
5. NPM khớp location `/api`, chuyển đến `nodered:1880`
6. Node-RED khớp `GET /api/diemthi`, chạy function JOIN 3 bảng
7. MariaDB trả 20 dòng điểm
8. Function thứ hai quy đổi điểm 10 → chữ A/B/C/D/F và hệ 4
9. Node `http response` trả JSON `{ok:1, msg:"thành công", tong_so_ban_ghi:20, du_lieu:[...]}`
10. JavaScript duyệt `du_lieu`, tạo 20 hàng bảng với cột: STT, Họ tên, Môn học, Điểm 10, Điểm chữ, Điểm 4

Luồng thay thế: Node-RED không kết nối được MariaDB → trả JSON `{ok:0, msg:"lỗi kết nối DB", tong_so_ban_ghi:0, du_lieu:[]}`; trang hiển thị thông báo lỗi.

Hậu điều kiện: Bảng điểm hiển thị đúng 20 dòng, khớp với dữ liệu trong `diemthi`, `sinhvien`, `monhoc`.

Use case **Cấu hình proxy và tên miền** được mô tả chi tiết ở Mục 5.3 và 5.7. Hai use case còn lại của quản trị viên là **thiết kế luồng API** và **quản trị dữ liệu** (Mục 5.5, 5.6).

## 3.6. Sơ đồ use case tổng quan

{{HINH: docs/images/diagrams/d2_use-case-tong-quan.png | Hình 3.1. Sơ đồ use case tổng quan của hệ thống | 12}}