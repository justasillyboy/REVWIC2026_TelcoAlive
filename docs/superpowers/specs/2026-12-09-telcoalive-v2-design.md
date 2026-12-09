# TelcoAlive v2: lớp dữ liệu trạm, bảng điều hành web, video làm lại

Ngày 09/12/2026. Thay cho các mục K3, K4 và phần video trong `docs/2026-12-07-song-song-design.md`. K1, K2 và kết quả vòng 1 giữ nguyên.

## Vì sao đổi

- **K3 cũ không đứng vững.** Camera + Hailo-8L đo mực nước thua một cảm biến phao hay siêu âm vài chục nghìn đồng: cảm biến rẻ hơn, gần như không tốn điện, và vẫn chạy khi trời tối hay mưa. Giám khảo sẽ hỏi đúng câu này.
- **Video cũ khó hiểu.** Video vào thẳng "bản sao số" mà chưa nói TelcoAlive dùng để làm gì. Cảnh 3D tối, nhiễu, và marker trạm trông như mưa.
- **Thể lệ cho phép mô phỏng.** "Mô phỏng được chấm theo độ tin cậy và mức độ đáp ứng bài toán, không mặc định thấp điểm hơn phần cứng", và vòng 1 không bắt buộc Demo/PoC. Vì vậy cảm biến và bảng điều hành được mô phỏng, có ghi rõ trên hình.

## TelcoAlive là gì (một câu, dùng thống nhất ở hồ sơ và video)

Khi thiên tai cắt điện lưới, TelcoAlive là **bộ điều phối trung lập cho cả ba nhà mạng**. Nó quyết định trạm nào phát, ở chế độ nào, để nhiều người nhất còn gọi được cứu hộ, cho tới khi điện về.

Bốn chức năng:

1. **Bản đồ phụ thuộc (K1):** cho biết thôn nào chỉ còn sống nhờ trạm nào. Không đổi so với bản cũ.
2. **Lập lịch luân phiên liên nhà mạng (K2):** chạy lại mỗi 15 phút. Mỗi lần chọn trạm phát và tắt lớp dung lượng, trong đó có 5G, qua O-RAN. Mạng khác roaming sang trạm đang phát. **Bản v3 (sau kiểm thử áp lực):** biết cây truyền dẫn viba (bật một trạm thì bật cả chuỗi phía trên); chế độ chỉ chuyển tiếp ở trạm trung chuyển (tắt vô tuyến, giữ viba, giả định 150 W); chi phí tính theo phần ắc quy còn lại. Xem `results/stress/README.md`.
3. **Lớp dữ liệu trạm (K3, đổi sau thực nghiệm 09/12)**
   - **Nguồn dữ liệu.** Hệ thống giám sát nhà trạm của nhà mạng đã có sẵn ở một phần trạm, ví dụ VNPT Thừa Thiên Huế giám sát 60/~400 trạm (điện lưới, máy nổ, ắc quy, nhiệt độ, đột nhập). TelcoAlive đọc dữ liệu đó. Ở trạm còn thiếu, đội gắn thêm **bộ đo rẻ**: kẹp dòng và áp ắc quy, cảm biến mực nước, mức nhiên liệu.
   - **Khối 1 quyết định đặt bộ đo ở đâu:** ưu tiên trạm là nguồn sóng duy nhất của nhiều người nhất.
   - **Kết quả mô phỏng** (`results/k3_telemetry/README.md`):
     - Khi không biết ắc quy thật, có thêm 8.155 người bị cô lập quá 24 giờ, tệ hơn ở 50/50 kịch bản.
     - Đặt 40 bộ đo theo Khối 1 thì bớt 4.665 người so với đặt ngẫu nhiên cùng số lượng, và ngang với khi biết toàn bộ 130 trạm.
   - **Dự báo ngập không giúp lịch** (thí nghiệm âm, `results/k3_flood/`). Vì vậy mực nước chỉ là cảnh báo cho người vận hành, không đưa vào bộ lập lịch.
   - **Pi 5 + Hailo-8L, vai trò thu hẹp:**
     - camera kiểm tra đường vào trạm, phục vụ hậu cần xăng dầu (vòng 2);
     - tự trị khi mất kết nối với trung tâm (luật cứng giữ lớp phủ khẩn cấp);
     - trạm mini cho buổi trình diễn chung kết.

     Đây không phải "mắt AI ở mọi trạm".
4. **Bảng điều hành (K4, làm thật bằng web):**
   - màn hình **kỹ sư nhà mạng**: lịch đề xuất, lý do, nút duyệt;
   - màn hình **ban chỉ huy xã**: thôn nào còn sóng, thôn nào sắp mất sóng trong X giờ tới;
   - **thẻ trạm**: cảm biến, ảnh sự kiện từ camera, dự báo thời gian sống.

## Thực nghiệm K3 (đã chạy 09/12)

- **Thí nghiệm 1, dự báo ngập.** Trạm đáy thung lũng có thể ngập. Bộ lập lịch "biết trước" dùng trước ắc quy của trạm sắp chìm. Kết quả: không giúp gì (83,82% = 83,82%). Dự đoán sai, đã báo đúng như vậy.
- **Thí nghiệm 2, độ phủ giám sát ắc quy.** Dự đoán ghi trước trong `sim/scripts/k3_telemetry.py`. Kết quả ở mục K3 bên trên.
- **Kết quả vòng 1 không đổi:** chạy lại `runs_round1.csv`, giống từng byte.

## Bảng điều hành web (K4)

- Một trang tĩnh trong `dashboard/`, gồm HTML, JS và dữ liệu JSON xuất từ mô phỏng: seed 26, v1, không ngập; trạm có giám sát theo phương án Khối 1.
- Không cần mạng ngoài. Nền là ảnh địa hình dựng từ DEM; ô dân cư, trạm và thôn vẽ bằng SVG hoặc canvas.
- Thanh thời gian 0–72 giờ.
- Tham số URL (`?t=…&view=…&site=…`) để quay video tất định, từng khung, bằng trình duyệt không giao diện.
- Có nhãn "Dữ liệu mô phỏng" thường trực trên màn hình.

## Video (khoảng 2:50)

| Phần | Nội dung | Hình |
|---|---|---|
| Mở | Yagi: VTV, "trạm không hỏng mà cạn điện", Cục trưởng cho roaming | VTV (giữ, cắt gọn) |
| Khoảng trống | Luân phiên bằng tay, chưa có công cụ trả lời bật trạm nào | 3D bản đồ |
| **TelcoAlive là gì** | Một câu định nghĩa, rồi 4 chức năng | Đồ họa 2D 4 thẻ |
| Chạy thử ở Bảo Yên | Vì sao chọn Bảo Yên: bản sao số địa hình và dân thật | 3D bản đồ, làm lại |
| K1 → K2 → 5G | Mất điện, thôn phụ thuộc, lịch luân phiên, tắt lớp 5G | 3D bản đồ, cảnh 5G làm bằng thẻ trạm trên dashboard |
| K3 | Trung tâm phải thấy ắc quy thật: Khối 1 chỉ ra 40 trạm cần bộ đo; không biết thì thêm 8 nghìn người bị cô lập | Dashboard (trạm đo thật / ước lượng) + 2D |
| K4 | Hai màn hình điều hành | Dashboard |
| Kết quả | Số vòng 1, cộng kết quả thí nghiệm ngập | 2D |
| Kết | Vòng tới, khẩu hiệu | 3D bình minh, làm lại màu |

- **Giọng đọc:** `vi-VN-NamMinhNeural`, `rate=+10%`. Phát âm chốt bằng mẫu nghe thử: TelcoAlive, 5G/4G, roaming, O-RAN, Raspberry Pi, Hailo. Phụ đề vẫn viết chuẩn.
- **Nhạc:** bản nhạc epic có giấy phép rõ (CC BY, ghi nguồn ở thẻ cuối), thay pad tự tổng hợp. Hạ âm lượng dưới lời đọc, nâng ở cảnh không lời.
- **Hình 3D**, một ngôn ngữ thống nhất là "ánh sáng = có sóng":
  - địa hình sáng hơn, bớt nhiễu (làm mượt DEM), có sông;
  - thôn là đốm sáng ấm, tắt đi khi mất sóng;
  - trạm là ghim lục giác nhỏ, màu theo nhà mạng, sáng khi phát, xám khi tắt;
  - vùng phủ là vệt mờ trên địa hình;
  - bỏ cảnh cột anten và vòng sóng, bỏ cảnh camera đồ chơi.

## Không làm

- Không phát sóng thật, không nói NES kéo dài X% (chưa đo).
- Không trình bày số mô phỏng như số đo thật. Mọi cảnh dùng dữ liệu cảm biến mô phỏng đều có nhãn.
- Không đổi số vòng 1 đã nộp trong hồ sơ.

## Phần để người làm tự quyết

Thư viện vẽ bản đồ cho dashboard, bố cục chi tiết, bản nhạc cụ thể, cách làm mượt DEM.

## Kiểm thử áp lực vùng núi (09/12, sau yêu cầu "test kĩ")

- 9 tình huống: viba, sạt lở, ngập trạm, mất điện dài, thiếu máy phát, ắc quy cũ, bão quét, tất cả cùng lúc, mô hình vòng 1.
- Mỗi tình huống chạy 50 kịch bản phát triển và 50 kịch bản giữ riêng.
- Phát hiện chính:
  - v1 không biết viba nên thua luân phiên bằng tay;
  - v3 thắng ở 9/9 tình huống, 50/50 kịch bản mỗi tình huống.
- Chi tiết, dự đoán ghi trước và nhật ký sửa lỗi: `results/stress/README.md`, `sim/scripts/stress_mountain.py`.
- Tên đề tài mới: **"TelcoAlive: Nền tảng bản sao số điều phối năng lượng mạng di động 4G/5G liên nhà mạng, duy trì liên lạc khẩn cấp cho vùng núi khi thiên tai gây mất điện diện rộng"**.
