# CHƯƠNG 2. CÔNG NGHỆ VÀ THIẾT KẾ CƠ SỞ DỮ LIỆU

## 2.1. Công nghệ sử dụng

| Công nghệ | Vai trò trong bài làm | Phiên bản |
|---|---|---|
| Ubuntu Server | Hệ điều hành máy ảo | 22.04.5 LTS |
| Docker Engine | Chạy container | 29.10.1 |
| Docker Compose | Quản lý nhiều container | v5.8.1 |
| Nginx Proxy Manager | Reverse proxy, định tuyến Host, quản trị SSL | latest |
| Node-RED | Tạo API low-code | 4.0.2 (base image) |
| MariaDB | Cơ sở dữ liệu quan hệ | 10.11 |
| phpMyAdmin | Quản trị DB qua web | latest |
| Portainer | Giám sát container | latest |
| Cloudflare Tunnel | Kết nối an toàn ra Internet | latest |

Bài làm dùng Ubuntu 22.04.5 LTS trên VMware Workstation với chế độ mạng NAT. Ở chế độ này máy ảo có IP riêng (192.168.146.135), ra Internet qua máy thật. Docker Compose khai báo chín dịch vụ trong một mạng bridge `web_net`; chỉ NPM công bố cổng 80/443/81 ra máy thật, các dịch vụ còn lại chỉ giao tiếp nội bộ.

## 2.2. Thiết kế cơ sở dữ liệu

### 2.2.1. Nguyên tắc chuẩn hóa

MariaDB là hệ quản trị cơ sở dữ liệu quan hệ mã nguồn mở, tương thích với MySQL. Dữ liệu tổ chức thành bảng với các cột có kiểu xác định; quan hệ giữa các bảng thể hiện bằng khóa ngoại, tức một cột của bảng con tham chiếu khóa chính của bảng cha, và ràng buộc này bảo đảm không thể tạo bản ghi con trỏ đến bảng cha không tồn tại.

Thiết kế quan hệ hướng tới việc giảm dư thừa. Nếu mỗi bản ghi sinh viên đều lặp lại tên lớp thì việc đổi tên lớp phải sửa nhiều dòng và dễ sai sót; tách lớp thành bảng riêng và để bảng sinh viên tham chiếu bằng mã lớp là cách chuẩn hóa đơn giản nhất. Bài làm áp dụng đúng cách này với bốn bảng `lop`, `sinhvien`, `monhoc` và `diemthi`: bảng điểm chỉ lưu khóa ngoại và điểm hệ 10, còn câu truy vấn trong luồng Node-RED nối ba bảng `diemthi`, `sinhvien`, `monhoc` để lấy họ tên, mã môn, tên môn và điểm số.

### 2.2.2. Lược đồ bốn bảng

```sql
CREATE TABLE lop (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ma_lop VARCHAR(20) NOT NULL UNIQUE,
    ten_lop VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE monhoc (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ma_mh VARCHAR(20) NOT NULL UNIQUE,
    ten_mh VARCHAR(100) NOT NULL,
    so_tin_chi INT NOT NULL DEFAULT 3
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE sinhvien (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten VARCHAR(100) NOT NULL,
    lop_id INT NULL,
    ngay_tao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sv_lop FOREIGN KEY (lop_id) REFERENCES lop(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE diemthi (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sinhvien_id INT NOT NULL,
    monhoc_id INT NOT NULL,
    diem_10 DECIMAL(4,2) NOT NULL,
    CONSTRAINT fk_dt_sv FOREIGN KEY (sinhvien_id) REFERENCES sinhvien(id),
    CONSTRAINT fk_dt_mh FOREIGN KEY (monhoc_id) REFERENCES monhoc(id),
    UNIQUE KEY uk_sv_mh (sinhvien_id, monhoc_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

### 2.2.3. Dữ liệu mẫu

```sql
INSERT INTO lop (ma_lop, ten_lop) VALUES
    ('59KMT', 'Kỹ thuật máy tính 59'),
    ('59CNTT', 'Công nghệ thông tin 59');

INSERT INTO monhoc (ma_mh, ten_mh, so_tin_chi) VALUES
    ('LTW', 'Lập trình Web', 3),
    ('CSDL', 'Cơ sở dữ liệu', 3),
    ('MMT', 'Mạng máy tính', 2),
    ('ATTT', 'An toàn thông tin', 3);

INSERT INTO sinhvien (ho_ten, lop_id) VALUES
    ('Trần Văn Khải', 1),
    ('Nguyễn Văn An', 1),
    ('Lê Thị Bình', 1),
    ('Phạm Minh Cường', 2),
    ('Hoàng Thị Dung', 2);

INSERT INTO diemthi (sinhvien_id, monhoc_id, diem_10) VALUES
    (1, 1, 9.5), (1, 2, 8.0), (1, 3, 7.5), (1, 4, 8.5),
    (2, 1, 6.5), (2, 2, 5.5), (2, 3, 7.0), (2, 4, 6.0),
    (3, 1, 4.0), (3, 2, 3.5), (3, 3, 5.0), (3, 4, 4.5),
    (4, 1, 8.5), (4, 2, 9.0), (4, 3, 8.0), (4, 4, 7.5),
    (5, 1, 7.0), (5, 2, 6.5), (5, 3, 7.5), (5, 4, 8.0);
```

Hai lớp, bốn môn, năm sinh viên, 20 bản ghi điểm. Điểm hệ 10 dùng `DECIMAL(4,2)` để tránh sai số khi so sánh ngưỡng quy đổi. Khóa duy nhất `uk_sv_mh` chặn việc nhập hai bản ghi điểm cho cùng một sinh viên ở cùng một môn.

## 2.3. Quy đổi điểm

| Điểm hệ 10 | Điểm chữ | Điểm hệ 4 |
|---|---|---|
| ≥ 8.5 | A | 4.0 |
| ≥ 7.0 | B | 3.0 |
| ≥ 5.5 | C | 2.0 |
| ≥ 4.0 | D | 1.0 |
| < 4.0 | F | 0.0 |

Thuật toán này được triển khai trong node function thứ hai của luồng Node-RED (xem Mục 5.5).