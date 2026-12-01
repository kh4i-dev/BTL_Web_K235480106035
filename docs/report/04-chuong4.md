# CHƯƠNG 4. THIẾT KẾ HỆ THỐNG

Chương này chuyển các yêu cầu ở Chương 3 thành thiết kế cụ thể, đi từ tổng thể đến chi tiết: nguyên tắc thiết kế, kiến trúc, sơ đồ triển khai, bảng định tuyến, biểu đồ tuần tự, lược đồ cơ sở dữ liệu và luồng Node-RED. Mỗi phần gắn với một tệp cấu hình thật trong kho mã nguồn để thiết kế và mã không lệch nhau.

## 4.1. Nguyên tắc thiết kế

Bốn nguyên tắc chi phối toàn bộ thiết kế. Thứ nhất là **một cổng vào duy nhất**: thay vì công bố nhiều cổng ra Internet, hệ thống chỉ để một lớp proxy nhận yêu cầu và phân phối theo tên miền, nhờ vậy giảm bề mặt tấn công, đơn giản hóa chứng chỉ và khiến việc thêm website mới chỉ là thêm một proxy host.

Thứ hai là **cấu hình bằng mã**: mọi thành phần được mô tả trong tệp văn bản nằm trong kho mã nguồn, gồm tệp compose cho hạ tầng, tệp SQL cho dữ liệu, tệp luồng cho API và tệp HTML cho giao diện.

Thứ ba là **gọi nhau bằng tên dịch vụ**: trong mạng Docker, mọi tham chiếu giữa các container dùng tên dịch vụ thay vì địa chỉ IP, nhờ vậy cấu hình không phụ thuộc thứ tự khởi động và không phải sửa khi dựng lại hệ thống.

Thứ tư là **tách dữ liệu khỏi mã**: token Cloudflare và mật khẩu cơ sở dữ liệu đọc từ biến môi trường, không ghi cứng trong compose hay luồng.

## 4.2. Kiến trúc tổng thể

{{HINH: docs/images/diagrams/d1_kien-truc-tong-the.png | Hình 4.1. Kiến trúc tổng thể của hệ thống | 12}}

Nginx Proxy Manager là nút trung tâm. Căn cứ vào header Host, công cụ này chọn proxy host tương ứng: yêu cầu cho tên miền thứ nhất đi đến `web1_app`, yêu cầu cho tên miền thứ hai đi đến `web2_app`. Riêng yêu cầu có tiền tố `/api` trên tên miền thứ hai được định tuyến đến `nodered:1880` thay vì container website; đây là điểm nối giữa Bài 1 và Bài 2, và cũng là lý do không phát sinh lỗi CORS.

Container `web2_app` phục vụ một tệp HTML có mã JavaScript gọi `fetch('/api/diemthi')`. Vì đường dẫn là tương đối, trình duyệt gửi yêu cầu đến chính tên miền đang mở, yêu cầu quay lại Nginx Proxy Manager rồi được chuyển đến Node-RED. Node-RED truy vấn MariaDB bằng node `mysql`, nhận mảng kết quả, đóng gói JSON và trả về theo đúng đường đã đi. MariaDB nằm ở cuối nhánh phải, chứa cơ sở dữ liệu `btvn_db` với bốn bảng và không công bố cổng ra ngoài.

## 4.3. Sơ đồ triển khai Docker

{{HINH: docs/images/diagrams/d3_trien-khai-docker.png | Hình 4.2. Sơ đồ triển khai các container trên máy ảo | 12.5}}

Ba container ở hàng trên cùng là lớp vào, gồm hai tiến trình `cloudflared` và Nginx Proxy Manager. Hai container website nằm cạnh NPM, mỗi container dùng image `nginx:alpine` và gắn một thư mục mã nguồn ở chế độ chỉ đọc. Nhánh phải gồm Node-RED, MariaDB và phpMyAdmin; container Portainer nằm ở hàng dưới, gắn socket Docker để đọc trạng thái các container khác.

Node-RED không dùng image chính thức mà dùng image tự dựng từ Dockerfile riêng, vì image chính thức không kèm gói kết nối MySQL.

{{BANG|Bảng 4.1. Cổng, volume và vai trò của từng dịch vụ trong tệp compose}}
| Dịch vụ | Cổng công bố | Volume | Vai trò |
|---|---|---|---|
| npm | 80, 443, 81 | npm_data, npm_letsencrypt | Cổng vào, định tuyến theo Host, giao diện quản trị |
| cloudflared-web1, cloudflared-web2 | Không | Không | Hai tunnel cho hai tên miền |
| nodered | 1880 | nodered_data | API đọc dữ liệu điểm thi |
| mariadb | Không | db_data, thư mục khởi tạo | Hệ quản trị cơ sở dữ liệu |
| phpmyadmin | 8081 | Không | Giao diện quản trị dữ liệu |
| web1_app, web2_app | Không | bind mount web1_html, web2_html (chỉ đọc) | Hai website tĩnh |
| portainer | 9000 | portainer_data, socket Docker | Giám sát container |

## 4.4. Thiết kế định tuyến tên miền và đường dẫn

Định tuyến quyết định toàn bộ hành vi của hệ thống nên được thiết kế thành bảng trước khi cấu hình. Bảng 4.2 mô tả ba quy tắc: hai quy tắc đầu phân biệt hai website theo Host, quy tắc thứ ba phân biệt API theo tiền tố đường dẫn và chỉ áp dụng trên tên miền thứ hai.

{{BANG|Bảng 4.2. Quy tắc định tuyến tại Nginx Proxy Manager}}
| Thứ tự | Điều kiện khớp | Đích chuyển tiếp | Ghi chú |
|---|---|---|---|
| 1 | Host là tên miền thứ nhất, mọi đường dẫn | http://web1_app:80 | Toàn bộ nội dung tĩnh của website 1 |
| 2 | Host là tên miền thứ hai, tiền tố `/api` | http://nodered:1880 | Custom Location, giữ nguyên đường dẫn gốc |
| 3 | Host là tên miền thứ hai, các đường dẫn còn lại | http://web2_app:80 | Nội dung tĩnh của website 2 |

Thứ tự khớp có ý nghĩa quan trọng. nginx ưu tiên location có tiền tố dài nhất nên quy tắc `/api` được chọn trước quy tắc `/` trên cùng một host; nếu khai báo sai tiền tố, yêu cầu `/api/diemthi` sẽ rơi vào container website và trả về lỗi 404 vì trong thư mục mã nguồn của website không có tệp nào tên như vậy.

Một quyết định đi kèm là giữ nguyên đường dẫn khi chuyển tiếp, vì Node-RED khai báo điểm cuối là `/api/diemthi`; nếu cắt bỏ tiền tố, Node-RED không tìm thấy luồng và trả về lỗi. Về phía Cloudflare, mỗi tên miền có một tunnel riêng và một route trỏ về `http://npm:80`, tách biệt với cấu hình nginx: Cloudflare chỉ biết đích là cổng 80 của NPM, còn NPM quyết định container đích, nên khi thay đổi cấu trúc bên trong chỉ cần sửa NPM.

## 4.5. Biểu đồ tuần tự gọi API

{{HINH: docs/images/diagrams/d5_tuan-tu-goi-api-cors.png | Hình 4.3. Biểu đồ tuần tự gọi API qua đường dẫn tương đối | 12.5}}

Thông điệp đầu tiên là `fetch('/api/diemthi')`. Vì đường dẫn tương đối, trình duyệt ghép với nguồn gốc hiện tại và gửi đến đúng tên miền đang mở; không có tên miền thứ hai nào xuất hiện trong yêu cầu nên trình duyệt không coi đây là yêu cầu khác nguồn gốc. Đây là toàn bộ lý do kỹ thuật khiến luồng này không vướng CORS.

NPM nhận yêu cầu, khớp location `/api` và chuyển đến `nodered:1880`. Node-RED khớp luồng `GET /api/diemthi`, chạy node function đầu tiên để gán câu truy vấn vào `msg.topic` rồi chuyển cho node mysql; node này mở kết nối đến MariaDB và thực thi câu truy vấn nối ba bảng `diemthi`, `sinhvien`, `monhoc`. MariaDB trả 20 dòng điểm, node function thứ hai quy đổi điểm hệ 10 sang điểm chữ và điểm hệ 4 rồi đóng gói mảng vào một đối tượng bốn trường và trả cho node http response. Phản hồi JSON đi ngược qua NPM về trình duyệt, mã JavaScript duyệt mảng `du_lieu` và tạo các hàng của bảng.

Luồng truy cập website tĩnh đơn giản hơn và là tập con của chuỗi trên: yêu cầu đi từ trình duyệt đến Cloudflare, qua tiến trình tunnel, vào NPM, đến container website rồi quay ngược theo đúng đường đã đi với mã 200 và nội dung HTML. Việc đặt API dưới tiền tố `/api` thay vì dùng tên miền riêng là quyết định then chốt: nếu dùng tên miền riêng, trình duyệt coi yêu cầu là khác nguồn gốc và phải cấu hình CORS ở phía Node-RED.

## 4.6. Thiết kế cơ sở dữ liệu

Cơ sở dữ liệu gồm bốn bảng theo ba quan hệ một nhiều. Hình 4.4 là lược đồ thực thể kết hợp: bảng `lop` ở bên trái, bảng `sinhvien` ở giữa phía trên, bảng `monhoc` ở giữa phía dưới và bảng `diemthi` ở bên phải; đường nối có ký hiệu 1 ở phía bảng cha và N ở phía bảng con.

{{HINH: docs/images/diagrams/d6_erd-co-so-du-lieu.png | Hình 4.4. Lược đồ thực thể kết hợp của cơ sở dữ liệu API | 12}}

Thiết kế này thay cho phương án ban đầu là một bảng duy nhất chứa cả tên lớp, tên môn và điểm. Phương án một bảng lặp lại tên lớp và tên môn ở mọi bản ghi điểm, không bảo đảm nhất quán khi đổi tên và không chặn được việc nhập trùng một môn của cùng sinh viên; tách thành bốn bảng chuẩn hóa giải quyết cả ba vấn đề, đổi lại phải viết câu truy vấn nối ba bảng khi đọc, và với 20 bản ghi mẫu thì chi phí nối không đáng kể.

{{BANG|Bảng 4.3. Cấu trúc bốn bảng lop, sinhvien, monhoc và diemthi}}
| Bảng | Cột | Kiểu dữ liệu | Ràng buộc | Ý nghĩa |
|---|---|---|---|---|
| lop | id | INT | Khóa chính, tự tăng | Định danh lớp |
| lop | ma_lop | VARCHAR(20) | Không rỗng, duy nhất | Mã lớp, ví dụ 59KMT |
| lop | ten_lop | VARCHAR(100) | Không rỗng | Tên đầy đủ của lớp |
| monhoc | id | INT | Khóa chính, tự tăng | Định danh môn học |
| monhoc | ma_mh | VARCHAR(20) | Không rỗng, duy nhất | Mã môn, ví dụ LTW |
| monhoc | ten_mh | VARCHAR(100) | Không rỗng | Tên môn học |
| monhoc | so_tin_chi | INT | Không rỗng, mặc định 3 | Số tín chỉ của môn |
| sinhvien | id | INT | Khóa chính, tự tăng | Định danh sinh viên |
| sinhvien | ho_ten | VARCHAR(100) | Không rỗng | Họ tên sinh viên |
| sinhvien | lop_id | INT | Khóa ngoại đến lop.id, cho phép rỗng | Lớp mà sinh viên thuộc về |
| sinhvien | ngay_tao | TIMESTAMP | Không rỗng, mặc định thời điểm hiện tại | Thời điểm tạo bản ghi |
| diemthi | id | INT | Khóa chính, tự tăng | Định danh bản ghi điểm |
| diemthi | sinhvien_id | INT | Khóa ngoại đến sinhvien.id | Sinh viên có điểm |
| diemthi | monhoc_id | INT | Khóa ngoại đến monhoc.id | Môn học được chấm |
| diemthi | diem_10 | DECIMAL(4,2) | Không rỗng | Điểm hệ 10, API quy đổi sang điểm chữ và điểm hệ 4 |

Cả bốn bảng dùng engine InnoDB để có ràng buộc khóa ngoại, bảng mã `utf8mb4` để lưu đúng tiếng Việt có dấu và đối chiếu `utf8mb4_unicode_ci` để so sánh không phân biệt hoa thường. Ba quyết định thiết kế đáng giải thích: cột `lop_id` cho phép rỗng vì có sinh viên mới nhập học chưa được xếp lớp; điểm hệ 10 dùng `DECIMAL(4,2)` thay vì số thực để tránh sai số khi so sánh ngưỡng quy đổi điểm; và khóa duy nhất `uk_sv_mh` trên cặp `sinhvien_id`, `monhoc_id` chặn việc nhập hai bản ghi điểm cho cùng một sinh viên ở cùng một môn.

Tệp SQL khởi tạo còn chứa dữ liệu mẫu gồm hai lớp, bốn môn học, năm sinh viên và 20 bản ghi điểm, nhờ vậy lần dựng đầu tiên có ngay dữ liệu để kiểm thử API mà không phải nhập tay qua phpMyAdmin. Trong môi trường thật, phần chèn dữ liệu mẫu nên tách khỏi tệp lược đồ để tránh đưa dữ liệu thử vào hệ thống sản xuất.

## 4.7. Thiết kế luồng Node-RED

Luồng API gồm năm node xử lý, một node cấu hình và một node theo dõi. Node `http in` nhận yêu cầu GET tại `/api/diemthi`; node function thứ nhất gán câu SELECT nối ba bảng vào `msg.topic` và đặt `msg.payload` là mảng rỗng; node `mysql` thực thi câu lệnh và trả kết quả vào `msg.payload`; node function thứ hai quy đổi điểm hệ 10 sang điểm chữ và điểm hệ 4 rồi đóng gói kết quả thành đối tượng bốn trường `ok`, `msg`, `tong_so_ban_ghi`, `du_lieu`; node `http response` ghi nội dung JSON vào phản hồi. Node `debug` nối song song để in kết quả ra thanh bên khi phát triển, còn node cấu hình `MySQLdatabase` giữ thông tin kết nối mà node mysql tham chiếu.

Cấu trúc bốn trường trong phản hồi là quyết định nhỏ nhưng ảnh hưởng đến mã phía client: trường `ok` cho phép client phân biệt thành công và thất bại mà không dựa vào mã trạng thái HTTP, trường `msg` mang thông điệp cho người đọc, trường `tong_so_ban_ghi` cho phép đối chiếu số bản ghi với độ dài mảng, và trường `du_lieu` chứa mảng điểm. Mỗi phần tử của mảng có sáu trường `ho_ten`, `ma_mh`, `ten_mh`, `diem_10`, `diem_chu`, `diem_4`, nhờ vậy phía client không phải tự quy đổi điểm. Cách đóng gói này giữ phản hồi có cấu trúc ổn định và dễ mở rộng, ví dụ thêm trường `total` khi cần phân trang.

Về xử lý lỗi, luồng hiện tại không có nhánh riêng cho trường hợp truy vấn thất bại. Nếu node mysql không kết nối được, Node-RED ghi lỗi vào log và yêu cầu HTTP không nhận được phản hồi có kiểm soát, dẫn đến lỗi phía client. Đây là điểm cần cải thiện và được nêu ở Mục 6.4; phương án bổ sung là thêm node catch nối vào một node http response trả mã 500 kèm thông điệp lỗi.

## 4.8. Tổng kết chương

Chương này đã trình bày năm sản phẩm thiết kế: kiến trúc tổng thể, sơ đồ triển khai, bảng định tuyến, biểu đồ tuần tự và lược đồ dữ liệu, kèm thiết kế luồng API. Điểm nối kỹ thuật của toàn bộ thiết kế là location `/api` trên proxy host của website thứ hai: nó biến một yêu cầu tưởng như khác nguồn gốc thành yêu cầu cùng nguồn gốc, và biến hai bài tập tách rời thành một chuỗi xử lý liên tục từ trình duyệt đến cơ sở dữ liệu. Chương 5 ghi lại quá trình hiện thực thiết kế này bằng lệnh và cấu hình cụ thể.