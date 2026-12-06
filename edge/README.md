# Đo điện năng mỗi lần suy luận: Pi 5 + Hailo-8L

Việc này cần phần cứng, nên Hiển làm trên Pi. Số liệu Jetson AGX Orin chỉ dùng để tham chiếu.

## 1. Chuẩn bị (thẻ nhớ RIÊNG, giữ nguyên thẻ đang chạy Hailo-10H của dự án UAV)

```bash
# Raspberry Pi OS 64-bit (Bookworm), rồi:
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y hailo-all      # stack cho dòng Hailo-8/8L (khác hailo-h10-all của Hailo-10H)
sudo reboot
hailortcli fw-control identify     # phải thấy Device Architecture: HAILO8L
hailortcli --version               # ghi lại phiên bản HailoRT
```

## 2. Lấy mô hình

- Tải một HEF segmentation biên dịch sẵn cho **hailo8l** từ Hailo Model Zoo (ví dụ `yolov8n_seg`).
- **Đúng phiên bản HailoRT** vừa cài; không lấy HEF lệch phiên bản (xem ADR-0011 của dự án UAV).

## 3. Đo

- Cắm **đồng hồ đo USB-C nối tiếp** giữa adapter nguồn và Pi. Lý do: PMIC của Pi 5 không đo dòng 5 V cấp cho AI HAT+, nên chỉ đồng hồ ngoài cho tổng điện năng thật.
- Đọc đồng hồ lúc nghỉ, rồi chạy:

```bash
python3 pi_power_bench.py --hef yolov8n_seg.hef --idle-s 60 --active-s 120 \
  --external-idle-w <W lúc nghỉ> --external-active-w <W lúc chạy> \
  --out results/pi5-hailo8l-$(date +%Y%m%d).json
```

- Nhập số đồng hồ ở giữa đoạn 120 giây đang chạy benchmark.
- Cuối buổi, ghi `throttled` và nhiệt độ có trong JSON.
- Nếu `hailortcli benchmark` không nhận cờ `-t` thì xem `hailortcli benchmark --help` và sửa danh sách lệnh trong `_measure`. Cờ này chưa được kiểm chứng trên thiết bị.

## 4. Tham chiếu Orin

Chạy cùng mô hình (ONNX/TensorRT) bằng quy trình đo INA3221 của `edge-multimodal-budget` (cần root trên board). Ghi J/suy luận vào `results/round1/README.md`.

## 5. Ảnh và clip cho video

Chụp ảnh và quay 15 giây camera nhìn mô hình tủ thiết bị có vạch nước (hộp nhựa + thước dán). Ước lượng mực nước thật thuộc vòng 2.
