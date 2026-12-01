FROM nodered/node-red:latest

# Cài node MySQL để Node-RED truy vấn MariaDB (node-red-node-mysql).
# Cài vào node_modules của image để palette node sẵn có khi khởi động,
# không bị volume /data che mất.
RUN npm install node-red-node-mysql@3.0.4

# Flow API điểm thi + script khởi tạo credentials từ biến môi trường.
COPY flows.json /opt/nodered/flows.json
COPY --chmod=0755 entrypoint.sh /opt/nodered/entrypoint.sh

ENTRYPOINT ["/opt/nodered/entrypoint.sh"]
