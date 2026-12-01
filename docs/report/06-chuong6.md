# CHƯƠNG 6. KẾT QUẢ, KIỂM THỬ VÀ ĐÁNH GIÁ

Chương này tổng hợp kết quả của hai bài, trình bày bảng kiểm thử với kịch bản và kết quả quan sát được, sau đó đánh giá ưu điểm, hạn chế và đề xuất hướng phát triển. Mọi kết luận trong chương đều dựa trên bằng chứng đã trình bày ở Chương 5.

## 6.1. Kết quả theo từng yêu cầu chức năng

Bảng 6.1 đối chiếu từng yêu cầu chức năng đặt ra ở Chương 3 với bằng chứng tương ứng và trạng thái đạt, để người đọc kiểm tra lại thay vì tin vào kết luận.

{{BANG|Bảng 6.1. Đối chiếu yêu cầu chức năng với bằng chứng thực hiện}}
| Mã | Nội dung rút gọn | Bằng chứng | Trạng thái |
|---|---|---|---|
| FR-01 | Máy ảo Linux trên phần mềm ảo hóa | Hình 5.1: nhân 6.8.0, kết quả `vmware` | Đạt |
| FR-02 | Docker và Compose hoạt động | Mục 5.1: Docker 29.10.1, Compose v5.8.1 | Đạt |
| FR-03 | Chín dịch vụ dựng bằng Compose | Hình 5.3: cả chín container ở trạng thái chạy | Đạt |
| FR-04 | Hai website trên hai tên miền | Hình 5.6 và 5.7: hai nội dung khác nhau | Đạt |
| FR-05 | Định tuyến theo giá trị Host | Hình 5.4 và hai website trả nội dung riêng | Đạt |
| FR-06 | Truy cập từ Internet qua HTTPS | Hình 5.8, 5.9: tunnel healthy, route trỏ `npm:80` | Đạt |
| FR-07 | API bằng luồng `http in` và `http response` | Hình 5.10: luồng năm node xử lý | Đạt |
| FR-08 | API đọc dữ liệu từ MariaDB | Hình 5.11, 5.13: đối chiếu bốn bảng dữ liệu | Đạt |
| FR-09 | Trang web gọi API và hiển thị bảng | Hình 5.7 và 5.13: bảng 20 dòng điểm | Đạt |
| FR-10 | Không phát sinh lỗi CORS | Mục 5.7: gọi qua đường dẫn tương đối | Đạt |
| FR-11 | Xem trạng thái container qua giao diện | Hình 5.12: danh sách container trong Portainer | Đạt |
| FR-12 | Dữ liệu tồn tại qua các lần dựng lại | Volume `db_data`, `nodered_data` trong tệp compose | Đạt |

Mười hai yêu cầu chức năng đều đạt. Riêng FR-12 cần giải thích thêm: bằng chứng là khai báo volume trong tệp compose cùng việc dữ liệu vẫn còn sau khi container được tạo lại trong quá trình phát triển. Báo cáo không trình bày một phép thử phá hủy dữ liệu có chủ đích, nên trạng thái đạt ở đây dựa trên cơ chế của Docker và cấu hình thực tế.

## 6.2. Kịch bản kiểm thử và kết quả

Kiểm thử được thực hiện theo tám kịch bản, mỗi kịch bản tập trung vào một hành vi quan sát được. Bảng 6.2 ghi lại kịch bản, cách thực hiện và kết quả thực tế.

{{BANG|Bảng 6.2. Kịch bản kiểm thử và kết quả}}
| Mã | Kịch bản | Cách thực hiện | Kết quả mong đợi | Kết quả thực tế |
|---|---|---|---|---|
| TC-01 | Truy cập website 1 qua tên miền | Mở tên miền thứ nhất bằng HTTPS | Trả trang giới thiệu của website 1 | Đúng, Hình 5.6 |
| TC-02 | Truy cập website 2 qua tên miền | Mở tên miền thứ hai bằng HTTPS | Trả trang có nút gọi API | Đúng, Hình 5.7 |
| TC-03 | Hai tên miền trả nội dung khác nhau | So sánh tiêu đề và bố cục hai trang | Hai nội dung độc lập, không trùng | Đúng |
| TC-04 | Gọi API qua đường dẫn tương đối | Bấm nút trên website 2 | Bảng 20 dòng điểm, không lỗi CORS | Đúng, Hình 5.7 |
| TC-05 | Gọi trực tiếp đường dẫn API | Mở `/api/diemthi` trên trình duyệt | JSON bốn trường, 20 phần tử | Đúng |
| TC-06 | Đối chiếu dữ liệu API với cơ sở dữ liệu | So sánh JSON với kết quả truy vấn trực tiếp | Khớp từng dòng về họ tên, môn học và điểm | Đúng, mục 5.9 |
| TC-07 | Kiểm tra mã ký tự tiếng Việt | Đọc tên sinh viên trên trang và trong JSON | Hiển thị đúng dấu, không lỗi mã | Đúng |
| TC-08 | Kiểm tra trạng thái dịch vụ | Chạy `docker compose ps` và mở Portainer | Chín container chạy, hai container healthy | Đúng, Hình 5.3 và 5.12 |

Ba kịch bản có giá trị chẩn đoán cao nhất là TC-04, TC-05 và TC-06. TC-04 kiểm tra toàn bộ chuỗi từ trình duyệt đến cơ sở dữ liệu trong một thao tác, nên nếu một mắt xích hỏng thì bảng không hiển thị. TC-05 tách phần API khỏi giao diện, giúp phân biệt lỗi ở tầng API với lỗi ở tầng giao diện. TC-06 kiểm tra tính đúng đắn của dữ liệu chứ không chỉ kiểm tra việc gọi thành công.

Kịch bản TC-07 được thực hiện vì lỗi mã ký tự khó phát hiện bằng mắt khi chỉ nhìn một dòng; cách kiểm tra là so sánh tên sinh viên trong phpMyAdmin, trong phản hồi JSON và trên trang web, nếu một trong ba nơi sai thì nguyên nhân thường nằm ở khai báo charset của kết nối hoặc của bảng. TC-08 kiểm tra thêm tính ổn định sau khi khởi động lại: sau lệnh `docker compose restart`, cả chín container trở lại trạng thái chạy và hai website vẫn truy cập được, xác nhận chính sách `restart: unless-stopped` hoạt động.

Một kịch bản không đạt như mong đợi ban đầu là TC-04. Khi mới thêm location `/api`, yêu cầu trả về lỗi 404 vì địa chỉ đích bị khai báo thiếu tiền tố hoặc cắt bỏ đường dẫn. Sau khi sửa để chuyển tiếp nguyên vẹn `/api/diemthi`, kết quả đúng; lỗi này được ghi lại vì nó minh họa một điểm dễ sai khi cấu hình reverse proxy.

## 6.3. Đánh giá ưu điểm

Ưu điểm thứ nhất là tính trọn vẹn của chuỗi triển khai và tính tái lập của cấu hình. Hệ thống đi hết từ tên miền công cộng qua lớp biên, qua proxy, đến ứng dụng và cơ sở dữ liệu, nhờ vậy bài làm phát hiện được những vấn đề chỉ xuất hiện khi các thành phần ghép lại; đồng thời toàn bộ hệ thống nằm trong các tệp văn bản thuộc kho mã nguồn nên người đọc dựng lại được từ đầu bằng cách làm theo Chương 5.

Ưu điểm thứ hai là cách xử lý CORS dựa trên thiết kế thay vì vá lỗi: thay vì thêm header cho phép mọi nguồn gốc, bài làm đưa API về cùng nguồn gốc bằng reverse proxy, cách này ít rủi ro hơn và giữ nguyên mô hình một cổng vào duy nhất, trong khi cách thêm `Access-Control-Allow-Origin: *` mở quyền đọc cho mọi trang.

Ưu điểm thứ ba là dữ liệu thật: API đọc từ MariaDB nên kiểm thử đối chiếu được bốn bảng dữ liệu và phát hiện được sai lệch, điều mà một mảng viết cứng không chứng minh được.

Ưu điểm thứ tư là phân tách tunnel: mỗi tên miền có tunnel riêng biệt, giảm rủi ro một tunnel hỏng ảnh hưởng cả hai website.

## 6.4. Hạn chế

Hạn chế thứ nhất là hệ thống chạy trên một máy chủ đơn lẻ, không có cân bằng tải, dự phòng hay chuyển đổi khi có sự cố.

Hạn chế thứ hai là API chưa có xác thực và phân quyền: ai biết đường dẫn đều đọc được dữ liệu, vì đặt API cùng nguồn gốc chỉ giải quyết CORS chứ không thay thế xác thực; với dữ liệu mẫu rủi ro thấp, còn với dữ liệu thật đây là lỗ hổng nghiêm trọng.

Hạn chế thứ ba là luồng Node-RED chưa có nhánh xử lý lỗi nên khi kết nối cơ sở dữ liệu thất bại, người dùng chỉ thấy lỗi chung trên trình duyệt và người vận hành phải đọc log mới biết nguyên nhân.

Hạn chế thứ tư là giao diện website thứ hai còn đơn giản với một nút và một bảng; đây là giới hạn có chủ đích để tập trung vào logic API.

Hạn chế thứ năm liên quan đến môi trường kiểm chứng: phần truy vấn cơ sở dữ liệu được kiểm chứng bổ sung trên máy cục bộ Windows do Docker Desktop không khởi động được engine. Mã nguồn giữ nguyên và kết quả khớp nhưng đây không phải bằng chứng chạy trong đúng môi trường container; một lần chạy lại toàn bộ bằng compose trên máy ảo sẽ khép kín chuỗi bằng chứng.

## 6.5. Hướng phát triển

Bốn hướng phát triển được đề xuất theo thứ tự ưu tiên:
1. **Xác thực API**: từ khóa truy cập trong header được kiểm tra ở node function đầu tiên đến tích hợp dịch vụ xác thực cấp token ngắn hạn, đi kèm phân quyền theo vai trò.
2. **Mở rộng API thành CRUD**: thêm, sửa, xóa để thành ứng dụng quản lý sinh viên hoàn chỉnh, khi đó cần chú ý kiểm tra dữ liệu vào, xử lý conflict và migration schema.
3. **Tự động hóa triển khai**: pipeline đọc tệp compose, dựng hệ thống và chạy bộ kiểm thử tự động.
4. **Quan sát và bảo mật cấu hình**: dịch vụ thu thập log và số liệu, chuyển mật khẩu và token từ tệp biến môi trường sang kho bí mật chuyên dụng, hoặc tối thiểu mã hóa tệp credential của Node-RED.

## 6.6. Tổng kết chương

Chương này đã đối chiếu mười hai yêu cầu chức năng với bằng chứng cụ thể, ghi lại tám kịch bản kiểm thử và đánh giá hệ thống theo bốn ưu điểm, năm hạn chế và bốn hướng phát triển. Hai bài đều hoàn thành ở mức chức năng, với một điểm cần lưu ý về phạm vi bằng chứng của phần cơ sở dữ liệu; các hạn chế nêu ra cho thấy khoảng cách giữa bài tập môn học và hệ thống thực tế.