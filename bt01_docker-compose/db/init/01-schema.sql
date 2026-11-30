-- 01-schema.sql
-- Khởi tạo CSDL cho API Node-RED GET /api/diemthi.
-- File này được MariaDB tự chạy một lần khi container khởi tạo lần đầu
-- (mount vào /docker-entrypoint-initdb.d). MARIADB_DATABASE (.env) là DB đích.
--
-- Thiết kế: lop (1) -- (N) sinhvien; sinhvien (1) -- (N) diemthi; monhoc (1) -- (N) diemthi

CREATE TABLE IF NOT EXISTS lop (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    ma_lop  VARCHAR(20)  NOT NULL UNIQUE,
    ten_lop VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS monhoc (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    ma_mh     VARCHAR(20)  NOT NULL UNIQUE,
    ten_mh    VARCHAR(100) NOT NULL,
    so_tin_chi INT NOT NULL DEFAULT 3
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sinhvien (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten   VARCHAR(100) NOT NULL,
    lop_id   INT          NULL,
    ngay_tao TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sv_lop FOREIGN KEY (lop_id) REFERENCES lop(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS diemthi (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    sinhvien_id INT     NOT NULL,
    monhoc_id   INT     NOT NULL,
    diem_10     DECIMAL(4,2) NOT NULL,
    CONSTRAINT fk_dt_sv FOREIGN KEY (sinhvien_id) REFERENCES sinhvien(id),
    CONSTRAINT fk_dt_mh FOREIGN KEY (monhoc_id) REFERENCES monhoc(id),
    UNIQUE KEY uk_sv_mh (sinhvien_id, monhoc_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Dữ liệu mẫu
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

-- Điểm mẫu (thang 10)
INSERT INTO diemthi (sinhvien_id, monhoc_id, diem_10) VALUES
    (1, 1, 9.5),  -- Khải LTW
    (1, 2, 8.0),  -- Khải CSDL
    (1, 3, 7.5),  -- Khải MMT
    (1, 4, 8.5),  -- Khải ATTT
    (2, 1, 6.5),  -- An LTW
    (2, 2, 5.5),  -- An CSDL
    (2, 3, 7.0),  -- An MMT
    (2, 4, 6.0),  -- An ATTT
    (3, 1, 4.0),  -- Bình LTW
    (3, 2, 3.5),  -- Bình CSDL
    (3, 3, 5.0),  -- Bình MMT
    (3, 4, 4.5),  -- Bình ATTT
    (4, 1, 8.5),  -- Cường LTW
    (4, 2, 9.0),  -- Cường CSDL
    (4, 3, 8.0),  -- Cường MMT
    (4, 4, 7.5),  -- Cường ATTT
    (5, 1, 7.0),  -- Dung LTW
    (5, 2, 6.5),  -- Dung CSDL
    (5, 3, 7.5),  -- Dung MMT
    (5, 4, 8.0);  -- Dung ATTT