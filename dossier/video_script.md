# Kịch bản video vòng 1: TelcoAlive (150 giây)

> **Bản nháp cũ, không còn dùng.** Lời đọc và dòng thời gian thật của video (bản 3, 13/12/2026) nằm ở `video/tools/narration.py` và `video/tools/timeline.py`; xem `video/README.md`. Một số con số dưới đây (ví dụ "3% dân-giờ") là của mô hình vòng 1 trước khi có viba.

Giọng đọc: tiếng Việt, chậm và rõ. Phụ đề trên mọi cảnh. Nhạc nền nhẹ.

| Thời gian | Hình ảnh | Lời đọc |
|---|---|---|
| 0–25 s | Ảnh báo chí Yagi (ghi nguồn), rồi chữ "6.285 trạm mất liên lạc. Phần lớn vì mất điện." Thêm ảnh thuyền chở xăng tới trạm ở Thái Nguyên 10/2025 | "Tháng 9/2024, bão Yagi làm hơn sáu nghìn trạm phát sóng tắt. Phần lớn không phải vì trạm hỏng, mà vì mất điện. Năm 2025, kỹ sư phải chở xăng bằng thuyền tới từng trạm bị cô lập." |
| 25–50 s | Trích Viettimes 7/2025 "phát sóng luân phiên", Thông tư 14/2025 Điều 9.1.g, câu "xác định rõ xã, thôn nào còn sóng" | "Các nhà mạng đã phải thỏa thuận phát sóng luân phiên bằng tay. Nhưng chưa có công cụ nào trả lời: bật trạm nào, của mạng nào, lúc nào, để nhiều người nhất còn gọi được cứu hộ?" |
| 50–95 s | `fig_dependency_map.png`, phóng vào một trạm đỏ đậm; rồi `fig_connected_over_time.png`, vẽ dần từng đường | "TelcoAlive tính vùng phủ theo địa hình và dân số để biết thôn nào chỉ còn sống nhờ trạm nào. Bộ lập lịch chọn trạm, tắt các lớp dung lượng tốn điện, trong đó có 5G, và luân phiên giữa các nhà mạng. Trong 50 kịch bản mất điện kiểu Yagi ở Bảo Yên, so với luân phiên bằng tay, TelcoAlive giữ thêm 3% dân-giờ có liên lạc và giảm một nửa số người bị cô lập quá 24 giờ. Nếu chọn mục tiêu công bằng, số người bị cô lập giảm từ hơn 21 nghìn xuống dưới một nghìn." |
| 95–125 s | Clip Pi 5 + Hailo-8L, đồng hồ USB-C; mô hình tủ thiết bị có vạch nước | "Tại mỗi trạm, một 'mắt AI' chạy trên Raspberry Pi 5 với Hailo-8L nhìn mực nước, lối vào và nhiên liệu, chỉ gửi vài trăm byte. Vì trạm đang sống bằng ắc quy, chúng tôi đo cả điện năng của chính AI." |
| 125–150 s | Lộ trình vòng 2, logo đội, link repo | "Vòng tới, chúng tôi thêm hậu cần xăng dầu, mạng 5G phần mềm chuẩn O-RAN không phát sóng, và trạm mini có ắc quy thật. TelcoAlive: giữ cho còn sóng, để mọi lời kêu cứu đều đến được." |

Kiểm tra trước khi nộp: thời lượng 120–180 giây; mọi số trên màn hình trùng `results/round1/README.md`; ảnh báo chí có ghi nguồn.
