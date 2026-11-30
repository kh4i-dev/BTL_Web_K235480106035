#!/bin/sh
set -e

# Node-RED lưu flow ở /data/flows.json và credentials ở /data/flows_cred.json.
# Luôn copy flow từ bản đóng gói trong image (đúng với source trong repo) để
# container chạy đúng phiên bản đã nộp.
mkdir -p /data
cp /opt/nodered/flows.json /data/flows.json

# Credentials MariaDB không nằm trong flows.json mà nằm riêng ở flows_cred.json.
# Sinh file này từ biến môi trường trong .env để không phải hard-code mật khẩu.
cat > /data/flows_cred.json <<EOF
{
    "mysqlcfg_mariadb": {
        "user": "${DB_USER}",
        "password": "${DB_PASSWORD}"
    }
}
EOF

exec /usr/src/node-red/entrypoint.sh "$@"
