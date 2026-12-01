# PHỤ LỤC A. TỆP CẤU HÌNH DOCKER COMPOSE ĐẦY ĐỦ

Phụ lục này chép tệp `bt01_docker-compose/docker-compose.yml` trong kho mã nguồn, chỉ viết lại một số khối theo dạng dòng ngắn tương đương để tiết kiệm chỗ in. Các giá trị trong dấu `${...}` được đọc từ tệp biến môi trường và không chứa giá trị thật.

{{CODE}}
name: lab-web

services:
  # Nginx Proxy Manager - điều phối theo Host (web1 / web2)
  npm:
    image: jc21/nginx-proxy-manager:latest
    container_name: npm
    restart: unless-stopped
    environment:
      INITIAL_ADMIN_EMAIL: ${NPM_ADMIN_EMAIL}
      INITIAL_ADMIN_PASSWORD: ${NPM_ADMIN_PASSWORD}
    ports:
      - "80:80"
      - "443:443"
      - "81:81"
    volumes:
      - npm_data:/data
      - npm_letsencrypt:/etc/letsencrypt
    networks: [web_net]

  # Cloudflare Tunnel cho web1.kh4idev.id.vn -> npm:80
  cloudflared-web1:
    image: cloudflare/cloudflared:latest
    container_name: cloudflared-web1
    restart: unless-stopped
    command: tunnel --no-autoupdate --protocol http2 run --token ${CLOUDFLARE_TOKEN_WEB1}
    networks: [web_net]
    depends_on:
      - npm

  # Cloudflare Tunnel cho web2.kh4idev.id.vn -> npm:80
  cloudflared-web2:
    image: cloudflare/cloudflared:latest
    container_name: cloudflared-web2
    restart: unless-stopped
    command: tunnel --no-autoupdate --protocol http2 run --token ${CLOUDFLARE_TOKEN_WEB2}
    networks: [web_net]
    depends_on:
      - npm

  # Node-RED API điểm thi
  nodered:
    build: ./nodered
    container_name: nodered
    restart: unless-stopped
    ports:
      - "1880:1880"
    volumes:
      - nodered_data:/data
    networks: [web_net]
    depends_on:
      mariadb:
        condition: service_healthy
    environment:
      DB_NAME: ${DB_NAME}
      DB_USER: ${DB_USER}
      DB_PASSWORD: ${DB_PASSWORD}

  # MariaDB
  mariadb:
    image: mariadb:10.11
    container_name: mariadb
    restart: unless-stopped
    environment:
      MARIADB_ROOT_PASSWORD: ${DB_ROOT_PASSWORD}
      MARIADB_DATABASE: ${DB_NAME}
      MARIADB_USER: ${DB_USER}
      MARIADB_PASSWORD: ${DB_PASSWORD}
    volumes:
      - db_data:/var/lib/mysql
      - ./db/init:/docker-entrypoint-initdb.d:ro
    networks: [web_net]
    healthcheck:
      test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]
      interval: 10s
      timeout: 5s
      retries: 5

  # phpMyAdmin
  phpmyadmin:
    image: phpmyadmin:latest
    container_name: phpmyadmin
    restart: unless-stopped
    environment:
      PMA_HOST: mariadb
    ports:
      - "8081:80"
    networks: [web_net]
    depends_on:
      mariadb:
        condition: service_healthy

  # Website 1 - nội dung tĩnh
  web1_app:
    image: nginx:alpine
    container_name: web1_app
    restart: unless-stopped
    volumes:
      - ./web1_html:/usr/share/nginx/html:ro
    networks: [web_net]

  # Website 2 - nội dung tĩnh + gọi API
  web2_app:
    image: nginx:alpine
    container_name: web2_app
    restart: unless-stopped
    volumes:
      - ./web2_html:/usr/share/nginx/html:ro
    networks: [web_net]

  # Portainer
  portainer:
    image: portainer/portainer-ce:latest
    container_name: portainer
    restart: unless-stopped
    ports:
      - "9000:9000"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - portainer_data:/data
    networks: [web_net]

volumes:
  npm_data:
  npm_letsencrypt:
  nodered_data:
  db_data:
  portainer_data:

networks:
  web_net:
    driver: bridge
{{/CODE}}

# PHỤ LỤC B. QUY TRÌNH DỰNG LẠI VÀ KIỂM THỬ NHANH

Phụ lục này ghi trình tự lệnh để dựng lại hệ thống từ kho mã nguồn và kiểm tra nhanh bốn hành vi quan trọng. Các lệnh chạy trên máy ảo Ubuntu, trong thư mục `bt01_docker-compose`.

{{CODE}}
# 1. Chuẩn bị biến môi trường (sao chép từ tệp mẫu rồi điền giá trị)
cp .env.example .env && nano .env

# 2. Dựng toàn bộ hệ thống và kiểm tra trạng thái
docker compose up -d
docker compose ps

# 3. Kiểm tra API trả JSON (qua tên miền website 2)
curl -s https://web2.kh4idev.id.vn/api/diemthi | head -c 400

# 4. Kiểm tra hai website trả nội dung khác nhau
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" https://web1.kh4idev.id.vn
curl -s -o /dev/null -w "%{http_code} %{size_download}\n" https://web2.kh4idev.id.vn

# 5. Kiểm tra dữ liệu gốc trong cơ sở dữ liệu
docker exec -it mariadb mariadb -u root -p btvn_db \
  -e "SELECT sv.ho_ten, mh.ma_mh, mh.ten_mh, dt.diem_10 FROM diemthi dt JOIN sinhvien sv ON sv.id = dt.sinhvien_id JOIN monhoc mh ON mh.id = dt.monhoc_id ORDER BY sv.ho_ten, mh.ma_mh;"

# 6. Xem log khi cần chẩn đoán
docker compose logs -f nodered
{{/CODE}}

Các lệnh trên tương ứng với bốn điểm dễ hỏng nhất của hệ thống. Lệnh thứ ba kiểm tra toàn bộ chuỗi từ tên miền đến cơ sở dữ liệu, lệnh thứ tư kiểm tra hai website có nội dung riêng, lệnh thứ năm kiểm tra dữ liệu gốc trong bảng để đối chiếu với phản hồi JSON, và lệnh thứ sáu dùng khi một trong các lệnh trước trả kết quả không như mong đợi.

Một lưu ý khi chạy lại trên máy đã có dữ liệu: các tệp trong thư mục `db/init` chỉ được nạp khi thư mục dữ liệu còn trống. Nếu đã sửa lược đồ mà muốn nạp lại, cần xóa volume dữ liệu bằng lệnh `docker compose down -v` rồi dựng lại; lệnh này xóa toàn bộ dữ liệu của MariaDB, Node-RED và Nginx Proxy Manager nên chỉ dùng trong môi trường phát triển.