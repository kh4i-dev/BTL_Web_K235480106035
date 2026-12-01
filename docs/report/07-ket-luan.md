# KẾT LUẬN

Bài tập lớn đã hoàn thành cả hai phần yêu cầu. Phần thứ nhất dựng được một máy ảo Ubuntu 22.04.5 LTS trên VMware, cài Docker Engine 29.10.1 và Docker Compose v5.8.1, mô tả chín dịch vụ trong một tệp compose và khởi động toàn bộ bằng một lệnh. Hai website tĩnh chạy trên hai tên miền riêng, được Nginx Proxy Manager định tuyến theo giá trị Host và được công bố ra Internet qua hai tunnel Cloudflare với chứng chỉ HTTPS hợp lệ. Phần thứ hai tạo được API `/api/diemthi` bằng Node-RED theo mô hình `http in` → truy vấn MariaDB (JOIN 3 bảng) → quy đổi điểm → `http response`, nối API với MariaDB để trả dữ liệu điểm thật, thêm location `/api` trên proxy host của website thứ hai và viết mã JavaScript gọi API bằng đường dẫn tương đối nên không phát sinh lỗi CORS.

Điểm đáng ghi nhận nhất của bài làm là việc nối hai bài thành một chuỗi kiểm chứng được từ đầu đến cuối. Một yêu cầu từ trình duyệt đi qua Cloudflare, qua tunnel, qua Nginx Proxy Manager, đến Node-RED, đến MariaDB rồi quay ngược về trang web với dữ liệu thật. Chính vì chuỗi này liên tục, các lỗi cấu hình như địa chỉ đích trong mạng Docker hay việc giữ nguyên đường dẫn khi chuyển tiếp mới bộc lộ và được sửa, thay vì bị che khuất bởi những thành phần hoạt động riêng lẻ.

Các bài học kinh nghiệm chính:
1. Kiểm chứng hệ thống theo từng lớp: trạng thái container, mạng nội bộ, reverse proxy, tunnel, tên miền, API, cơ sở dữ liệu và giao diện.
2. Dùng tên dịch vụ trong mạng Docker để các container giao tiếp ổn định, không phụ thuộc địa chỉ IP có thể thay đổi.
3. Giữ hợp đồng đường dẫn API nhất quán giữa Node-RED, reverse proxy và mã JavaScript phía trình duyệt.
4. Dùng đường dẫn tương đối cùng origin khi website gọi API để tránh phát sinh cấu hình CORS không cần thiết.
5. Tách token và mật khẩu khỏi cấu hình công khai. Chỉ đưa `.env.example` lên GitHub; kiểm tra trạng thái Git và nội dung sắp công khai trước khi push.
6. Ghi nhận trung thực giới hạn của môi trường và từng loại bằng chứng. Không trình bày ảnh chạy cục bộ như bằng chứng của hệ thống Docker trên máy ảo.
7. Chụp ảnh đúng quy cách ngay tại thời điểm kiểm chứng. Ảnh phải toàn màn hình, thấy URL, taskbar và ngày giờ hệ thống, không cắt ghép hay chỉnh sửa.

Hệ thống hiện tại đáp ứng đầy đủ yêu cầu chức năng của đề bài. Các hạn chế và hướng phát triển đã nêu ở Chương 6 cho thấy con đường mở rộng để đưa bài tập này gần hơn với hệ thống thực tế.