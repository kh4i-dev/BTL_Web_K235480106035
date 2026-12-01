# CHƯƠNG 5. TRIỂN KHAI VÀ CÀI ĐẶT

Chương này ghi lại quá trình hiện thực thiết kế ở Chương 4 theo đúng thứ tự thao tác, tách rõ phần của Bài 1 (mục 5.1 đến 5.4) và phần của Bài 2 (mục 5.5 đến 5.7), sau đó là phần quản trị giám sát và phần kiểm chứng đầu-cuối. Mỗi mục dẫn lệnh hoặc tệp cấu hình thật kèm ảnh chụp màn hình tương ứng.

## 5.1. Bài 1: giả lập hệ điều hành Linux và cài đặt Docker

Máy ảo được cấp bốn nhân xử lý ảo và tám gigabyte bộ nhớ, đủ cho chín container trong đó MariaDB là thành phần tiêu tốn bộ nhớ nhiều nhất; địa chỉ mạng do VMware cấp ở chế độ NAT và máy ảo đi ra Internet qua máy thật. Bước đầu tiên là xác nhận máy ảo chạy đúng hệ điều hành và đang chạy trong môi trường ảo hóa. Hai lệnh `uname -a` và `systemd-detect-virt` trả về thông tin nhân Linux và tên phần mềm ảo hóa; Hình 5.1 là kết quả trên terminal của máy ảo.

{{HINH: images/01-os-vmware.png | Hình 5.1. Kết quả kiểm tra hệ điều hành và môi trường ảo hóa trên máy ảo | 10}}

Kết quả cho thấy nhân Linux 6.8.0 chạy trên bản Ubuntu 22.04.5 LTS và `systemd-detect-virt` trả về `vmware`, xác nhận máy đang chạy trong VMware chứ không phải vật lý.

Bước tiếp theo là cài Docker từ kho chính thức, gói gọn `docker-ce` và `docker-compose-plugin`. Lệnh `docker --version` và `docker compose version` xác nhận Docker Engine 29.10.1 và Compose v5.8.1.

{{HINH: images/02-docker-version.png | Hình 5.2. Phiên bản Docker và Compose trên máy ảo | 10}}

## 5.2. Bài 1: dựng các dịch vụ bằng Docker Compose

Tệp `bt01_docker-compose/docker-compose.yml` khai báo chín dịch vụ, năm volume, một mạng `web_net` bridge. Chạy `docker compose up -d` trong thư mục compose khởi động toàn bộ. Lệnh `docker compose ps` sau đó cho thấy chín container ở trạng thái running, trong đó MariaDB và Node-RED được đánh dấu healthy.

{{HINH: images/03-docker-services.png | Hình 5.3. Trạng thái chín container sau khi dựng hệ thống | 10}}

## 5.3. Bài 1: cấu hình hai website trên hai tên miền

Truy cập giao diện NPM tại `http://<IP_VM>:81`, đăng nhập admin, tạo hai Proxy Host:
- Host 1: `web1.kh4idev.id.vn` → Forward `http://web1_app:80`
- Host 2: `web2.kh4idev.id.vn` → Forward `http://web2_app:80`, thêm Custom Location `/api` → `http://nodered:1880` (giữ nguyên đường dẫn)

{{HINH: images/04-npm-proxy-hosts.png | Hình 5.4. Danh sách hai proxy host trong Nginx Proxy Manager | 10.5}}
{{HINH: images/05-npm-web2-location.png | Hình 5.5. Custom Location `/api` trỏ về nodered:1880 | 10}}

Kiểm tra trên trình duyệt:
- `https://web1.kh4idev.id.vn` → website 1 (Hình 5.6)
- `https://web2.kh4idev.id.vn` → website 2 có nút "Gọi API Điểm thi" (Hình 5.7)

{{HINH: images/08-web1.png | Hình 5.6. Website thứ nhất truy cập qua tên miền thứ nhất | 10}}
{{HINH: images/09-web2-api.png | Hình 5.7. Website thứ hai trước khi gọi API | 10}}

Việc cả hai tên miền cùng trả nội dung đúng là bằng chứng cho FR-04 và FR-05. Điểm cần kiểm tra thêm là tính độc lập: tiêu đề, bố cục và nội dung trong hai hình khác nhau hoàn toàn, xác nhận định tuyến theo Host hoạt động đúng chứ không phải cả hai tên miền cùng trả một website.

## 5.4. Bài 1: công bố hệ thống ra Internet bằng Cloudflare Tunnel

Hai tunnel của bài làm được tạo trong bảng điều khiển Cloudflare, mỗi tunnel gắn với một tên miền và có một route trỏ về `http://npm:80`. Hình 5.8 là bảng bản ghi DNS của miền `kh4idev.id.vn`: `web1.kh4idev.id.vn` trỏ tới tunnel `web` và `web2.kh4idev.id.vn` trỏ tới tunnel `web2`, cả hai bản ghi đều ở trạng thái proxied. Hình 5.9 là danh sách tunnel sau khi lọc theo tiền tố `web`, cả hai đều ở trạng thái Healthy.

{{HINH: images/06-cloudflare-hostnames.png | Hình 5.8. Hai bản ghi DNS của website trỏ tới hai tunnel riêng | 10.5}}
{{HINH: images/13-cloudflare-tunnels.png | Hình 5.9. Hai tunnel web và web2 ở trạng thái Healthy | 10.5}}

Mỗi tunnel có một token, được đưa vào biến môi trường và truyền cho container qua lệnh khởi động thay vì ghi trong tệp compose; đây là cách thực hiện yêu cầu NFR-03. Địa chỉ đích `http://npm:80` hoạt động được vì container `cloudflared` chạy trong cùng mạng `web_net` với NPM; nếu chạy `cloudflared` trực tiếp trên máy ảo thì địa chỉ phải là `http://localhost:80`, và đây là chi tiết dễ nhầm nên bài làm chọn cách chạy tunnel trong container.

Sau khi cấu hình, trạng thái tunnel chuyển sang healthy, xác nhận tiến trình `cloudflared` đã thiết lập kết nối ra hạ tầng Cloudflare và sẵn sàng nhận lưu lượng. Kết hợp với Hình 5.6 và 5.7, chuỗi từ trình duyệt qua Cloudflare, qua tunnel, qua NPM đến container đã được kiểm chứng đầy đủ, đáp ứng yêu cầu FR-06.

## 5.5. Bài 2: thiết kế luồng API trong Node-RED

Luồng API gồm năm node xử lý bố trí theo chiều ngang: node `http in` nhận yêu cầu GET tại `/api/diemthi`, node function thứ nhất gán câu truy vấn nối ba bảng vào `msg.topic`, node `mysql` thực thi câu lệnh, node function thứ hai quy đổi điểm và đóng gói kết quả, node `http response` trả phản hồi. Hình 5.10 là giao diện Node-RED với luồng đã hoàn chỉnh.

{{HINH: images/07-nodered-flow.png | Hình 5.10. Luồng API trong giao diện Node-RED | 10}}

Mã trong hai node function được trích nguyên văn dưới đây. Node thứ nhất nối ba bảng để lấy họ tên, mã môn, tên môn và điểm hệ 10; node thứ hai chuyển điểm hệ 10 sang điểm chữ A/B/C/D/F và điểm hệ 4 tương ứng rồi đóng gói phản hồi.

{{CODE}}
// Node "Truy vấn JOIN 3 bảng"
msg.topic = "SELECT sv.ho_ten, mh.ma_mh, mh.ten_mh, dt.diem_10 " +
    "FROM diemthi dt " +
    "JOIN sinhvien sv ON sv.id = dt.sinhvien_id " +
    "JOIN monhoc mh ON mh.id = dt.monhoc_id " +
    "ORDER BY sv.ho_ten, mh.ma_mh";
msg.payload = [];
return msg;

// Node "Chuyển đổi điểm 10 → chữ (A/B/C/D/F)"
const rows = msg.payload;
const result = [];

rows.forEach(r => {
    const diem10 = Number(r.diem_10);
    let diemChu, diem4;

    if (diem10 >= 8.5) { diemChu = 'A'; diem4 = 4.0; }
    else if (diem10 >= 7.0) { diemChu = 'B'; diem4 = 3.0; }
    else if (diem10 >= 5.5) { diemChu = 'C'; diem4 = 2.0; }
    else if (diem10 >= 4.0) { diemChu = 'D'; diem4 = 1.0; }
    else { diemChu = 'F'; diem4 = 0.0; }

    result.push({
        ho_ten: r.ho_ten,
        ma_mh: r.ma_mh,
        ten_mh: r.ten_mh,
        diem_10: diem10,
        diem_chu: diemChu,
        diem_4: diem4
    });
});

msg.payload = {
    ok: 1,
    msg: "thành công",
    tong_so_ban_ghi: result.length,
    du_lieu: result
};
return msg;
{{/CODE}}

## 5.6. Bài 2: tạo cơ sở dữ liệu cho API

Cơ sở dữ liệu được tạo tự động từ tệp SQL đặt trong thư mục `db/init`; MariaDB nạp tệp này trong lần khởi động đầu tiên khi thư mục dữ liệu còn trống. Đoạn trích dưới đây lược bỏ các chỉ thị engine và bảng mã đã trình bày ở mục 4.6.

{{CODE}}
CREATE TABLE IF NOT EXISTS lop (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    ma_lop  VARCHAR(20)  NOT NULL UNIQUE,
    ten_lop VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS monhoc (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    ma_mh      VARCHAR(20)  NOT NULL UNIQUE,
    ten_mh     VARCHAR(100) NOT NULL,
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
{{/CODE}}

Hình 5.11 là giao diện phpMyAdmin sau khi hệ thống khởi động, hiển thị bốn bảng và dữ liệu đã nạp; ảnh chụp này là bằng chứng cho việc tệp SQL được thực thi tự động, không cần thao tác nhập tay.

{{HINH: images/11-phpmyadmin.png | Hình 5.11. Bốn bảng dữ liệu trong phpMyAdmin sau lần khởi động đầu | 10.5}}

Một điểm cần kiểm tra là bảng mã ký tự: nếu cơ sở dữ liệu tạo với bảng mã mặc định `latin1` thì tên tiếng Việt sẽ sai khi hiển thị. Trong bài làm, cả bốn bảng khai báo rõ `utf8mb4` và kết nối từ Node-RED khai báo charset UTF8; hai khai báo này phải khớp nhau vì chỉ đúng một phía thì dữ liệu vẫn có thể sai mã.

## 5.7. Bài 2: cấu hình nginx và mã JavaScript gọi API

Phần cấu hình quyết định việc gọi API không lỗi CORS nằm ở proxy host của tên miền thứ hai. Một Custom Location với tiền tố `/api` được thêm vào, trỏ về `nodered` cổng 1880 với sơ đồ `http`. Không có tham số nào cắt bỏ tiền tố, nhờ vậy đường dẫn `/api/diemthi` đến Node-RED nguyên vẹn và khớp đúng luồng đã thiết kế; đây là chi tiết từng gây lỗi 404 trong lần cấu hình đầu và được ghi lại ở mục 6.2. Lần kiểm tra lại trên trình duyệt cho phản hồi đúng bốn trường như thiết kế: cờ `ok` bằng 1, thông điệp thành công, tổng số bản ghi bằng 20 và mảng 20 dòng điểm, đồng thời là bằng chứng cho FR-07 và FR-08.

Mã JavaScript trong trang được viết theo hướng đơn giản, không dùng thư viện ngoài. Đoạn trích dưới đây là hàm chính, giữ nguyên cách viết trong tệp `index.html` của kho mã nguồn.

{{CODE}}
async function loadData() {
    const status = document.getElementById('status');
    const tbl = document.getElementById('tbl');
    const tbody = document.getElementById('content');
    status.textContent = 'Đang gửi yêu cầu...';
    tbl.style.display = 'none';
    tbody.replaceChildren();

    try {
        // Đường dẫn cùng origin để tránh cấu hình CORS và Mixed Content.
        const res = await fetch('/api/diemthi', {
            headers: { Accept: 'application/json' }
        });
        if (!res.ok) {
            throw new Error(`Máy chủ trả về HTTP ${res.status}`);
        }

        const data = await res.json();
        if (data.ok !== 1 || !Array.isArray(data.du_lieu)) {
            throw new Error(data.msg || 'Dữ liệu API không đúng định dạng mong đợi');
        }

        status.textContent = `Phản hồi: ${data.msg} (${data.tong_so_ban_ghi} bản ghi)`;
        data.du_lieu.forEach((item, index) => {
            const row = document.createElement('tr');
            const cell = document.createElement('td');
            cell.textContent = String(index + 1);
            row.appendChild(cell);

            const cellTen = document.createElement('td');
            cellTen.textContent = String(item.ho_ten ?? '');
            row.appendChild(cellTen);

            const cellMon = document.createElement('td');
            cellMon.textContent = `${item.ma_mh} - ${item.ten_mh}`;
            row.appendChild(cellMon);

            const cellDiem10 = document.createElement('td');
            cellDiem10.textContent = Number(item.diem_10).toFixed(1);
            row.appendChild(cellDiem10);

            const cellDiemChu = document.createElement('td');
            cellDiemChu.textContent = item.diem_chu;
            row.appendChild(cellDiemChu);

            const cellDiem4 = document.createElement('td');
            cellDiem4.textContent = Number(item.diem_4).toFixed(1);
            row.appendChild(cellDiem4);

            tbody.appendChild(row);
        });
        tbl.style.display = 'table';
    } catch (e) {
        status.textContent = `Lỗi gọi API: ${e.message}`;
    }
}
{{/CODE}}

Ba chi tiết đáng chú ý trong đoạn mã: đường dẫn `'/api/diemthi'` là tương đối nên mã chạy được ở cả môi trường thật và môi trường thử; mã kiểm tra `data.ok === 1` và kiểu của mảng `du_lieu` trước khi đọc nên lỗi nghiệp vụ không làm hỏng giao diện; và khối `try` cùng `catch` bao toàn bộ phần gọi nên lỗi mạng được hiển thị cho người dùng thay vì im lặng. Cách hiển thị dùng `textContent` cho từng ô nên nội dung từ phản hồi API không được chèn thẳng vào HTML, an toàn hơn so với `innerHTML` khi mở rộng cho dữ liệu do người dùng nhập.

## 5.8. Quản trị và giám sát hệ thống

Portainer được dùng để theo dõi trạng thái container qua giao diện; Hình 5.12 là màn hình danh sách container với trạng thái và cổng của từng dịch vụ, là bằng chứng cho yêu cầu FR-11. Công cụ này hữu ích khi cần chẩn đoán nhanh vì xem được container vừa khởi động lại, đọc log mà không cần gõ lệnh và kiểm tra cổng đang ánh xạ; song song, hai lệnh `docker compose ps` và `docker compose logs -f nodered` được dùng thường xuyên.

{{HINH: images/12-portainer.png | Hình 5.12. Giao diện Portainer hiển thị các container đang chạy | 10}}

## 5.9. Kiểm chứng đầu-cuối trên tên miền thật

Sau khi toàn bộ hệ thống đã chạy trên máy ảo, bài làm kiểm chứng lại chuỗi xử lý từ trình duyệt trên Internet đến cơ sở dữ liệu. Một lần gọi `https://web2.kh4idev.id.vn/api/diemthi` trả HTTP 200 với nội dung JSON gồm bốn trường `ok`, `msg`, `tong_so_ban_ghi` và `du_lieu`; trong đó `ok` bằng 1 và `tong_so_ban_ghi` bằng 20, đúng bằng số bản ghi trong bảng `diemthi`.

{{HINH: images/10-api-json.png | Hình 5.13. Phản hồi JSON của API /api/diemthi trên tên miền thứ hai | 10.5}}

Kết quả đối chiếu ba tầng như sau. Truy vấn trực tiếp trong MariaDB bằng câu lệnh nối ba bảng trả 20 dòng; đối chiếu từng dòng với phản hồi JSON cho thấy họ tên, mã môn, tên môn và điểm hệ 10 khớp hoàn toàn. Điểm chữ và điểm hệ 4 trong phản hồi cũng khớp với ngưỡng quy đổi ở Bảng 5.1. Bảng hiển thị trên website thứ hai (Hình 5.7) hiện đúng 20 dòng với các cột Điểm 10, Điểm chữ và Điểm hệ 4 tương ứng, nên ba tầng dữ liệu khớp nhau là bằng chứng cho yêu cầu NFR-04.

{{BANG|Bảng 5.1. Quy tắc quy đổi điểm hệ 10 sang điểm chữ và điểm hệ 4}}
| Điểm hệ 10 | Điểm chữ | Điểm hệ 4 |
|---|---|---|
| Từ 8.5 đến 10 | A | 4.0 |
| Từ 7.0 đến dưới 8.5 | B | 3.0 |
| Từ 5.5 đến dưới 7.0 | C | 2.0 |
| Từ 4.0 đến dưới 5.5 | D | 1.0 |
| Dưới 4.0 | F | 0.0 |

Cần ghi rõ phạm vi của nhóm bằng chứng này: Hình 5.13 chụp phản hồi JSON từ chính tên miền công khai nên chứng minh được toàn bộ chuỗi Cloudflare, Nginx Proxy Manager, Node-RED và MariaDB; còn Hình 5.1 đến Hình 5.12 chụp từng thành phần riêng lẻ nên chứng minh chi tiết cấu hình của từng lớp. Hai nhóm bổ sung nhau và cùng được trình bày để người đọc đánh giá đúng phạm vi từng bằng chứng.

## 5.10. Tổng kết chương

Chương này đã ghi lại quá trình triển khai theo trình tự thao tác: kiểm tra máy ảo, cài Docker, dựng chín container, cấu hình hai proxy host, tạo hai tunnel, thiết kế luồng API, tạo cơ sở dữ liệu, thêm location `/api` và viết mã gọi API. Ba yêu cầu khó nhất là FR-04, FR-08, FR-10 đều có bằng chứng trực tiếp. Chương 6 tổng hợp kết quả thành bảng kiểm thử, đánh giá ưu nhược điểm và đề xuất hướng phát triển.