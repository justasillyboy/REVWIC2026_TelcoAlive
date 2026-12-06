# ĐỀ XUẤT Ý TƯỞNG VÒNG 1 (SƠ LOẠI) – WIC-2026

<!-- Bản nháp nội dung để đổ vào mẫu WIC-02. Tối đa 05 trang kể cả bìa. Ngân sách trang ghi ở từng mục. -->

## 1. Thông tin chung (bìa, ≤ 0,5 trang)

- **Tên đội thi:** [đội điền]
- **Trường:** [đội điền]
- **Tên đề tài:** Sóng Sống: điều phối phát sóng luân phiên liên nhà mạng giữ liên lạc cho vùng thiên tai khi mất điện lưới
- **Thành viên (họ tên, vai trò):** [đội điền]; Đỗ Minh Hiển: trưởng nhóm, AI biên và mạng vô tuyến
- **Nhóm chủ đề:** Nông thôn thông minh và hòa nhập số (cảnh báo sớm, ứng phó thiên tai, cứu hộ cứu nạn)
- **05 từ khóa:** phát sóng luân phiên; roaming khẩn cấp; tiết kiệm năng lượng 5G NR; AI biên; liên lạc thiên tai
- **Giá trị đề xuất trong một câu:** Khi bão lũ cắt điện, Sóng Sống lập lịch phát sóng luân phiên liên nhà mạng để giữ liên lạc cho nhiều người nhất, lâu nhất, và không để thôn nào bị cô lập quá 24 giờ.
- **Loại dữ liệu:** công khai (WorldPop 2020, Copernicus DEM GLO-30, OpenCelliD, báo chí và văn bản pháp luật) và **tổng hợp** (vị trí trạm vùng núi, công suất, ắc quy). Không dùng dữ liệu người dùng hay dữ liệu vận hành của nhà mạng.

## 2. Vấn đề và người dùng (≤ 0,75 trang)

**Thiên tai cắt điện, không phải cắt trạm.**
- Bão Yagi (9/2024) làm 6.285 trạm thu phát sóng ở 15 tỉnh mất liên lạc, phần lớn do mất điện lưới. Hơn 3.000 trạm chỉ sống lại sau khoảng 2 ngày, khi máy phát di động tới.
- Tại Lào Cai, 395/1.221 trạm hư hỏng và 15 xã mất sóng của cả 3 nhà mạng, đúng lúc lực lượng cứu hộ tìm kiếm người mất tích ở Làng Nủ.
- Bộ TT&TT phải hoãn tắt sóng 2G một tháng để giữ liên lạc cho vùng bão (Thông tư 10/2024/TT-BTTTT).
- Lũ tháng 10/2025 ở Thái Nguyên: nhà mạng dùng khoảng 50 thuyền, xuồng để tiếp tế xăng dầu cho trạm bị cô lập.

**Cách làm hiện nay là thủ công.**
- Bão Wipha (7/2025, Thanh Hóa): theo chỉ đạo của Bộ KH&CN, các nhà mạng "thỏa thuận thống nhất để phát sóng luân phiên; các nhà mạng còn lại roaming với nhà mạng có sóng để tiết kiệm nhiên liệu".
- Thông tư 14/2025/TT-BKHCN (Điều 9.1.g) quy định roaming giữa các mạng khi có ít nhất một mạng mất liên lạc. Điều 11.2.b yêu cầu mỗi xã có trạm kiên cố chịu rủi ro thiên tai cấp 4.
- Hội nghị phòng chống thiên tai của Bộ KH&CN (11/2026) yêu cầu "xác định rõ xã, thôn nào còn sóng, không chỉ đếm trạm hỏng".
- Chưa có công cụ nào trả lời: **bật trạm nào, của mạng nào, lúc nào, để nhiều người nhất còn gọi được cứu hộ?**

**Người dùng:**
- (1) Kỹ sư điều hành, ứng cứu thông tin của nhà mạng: quyết định lịch phát sóng và điều xăng, máy phát.
- (2) Ban chỉ huy phòng thủ dân sự xã: cần biết thôn nào còn sóng, lúc nào.
- (3) Người dân vùng núi, phần đông là đồng bào dân tộc thiểu số: hưởng lợi cuối cùng.
- Bằng chứng phỏng vấn: [điền từ `evidence_log.md`: ≥ 2 kỹ sư nhà mạng, ≥ 1 cán bộ xã].

## 3. Khoảng trống hiện tại (≤ 0,5 trang)

- **Luân phiên bằng tay:** không có lịch tối ưu, không đo được bao nhiêu người còn sóng, không gắn với hậu cần nhiên liệu.
- **Nghiên cứu quốc tế gần nhất** (Politecnico di Torino, 2026) cho cụm trạm phủ thay nhau theo mức ắc quy, kéo dài thời gian sống từ 2,5 giờ lên 5 giờ. Nhưng công trình này:
  - giả định lưới đô thị dày (19 trạm cách nhau 500 m) và một nhà mạng;
  - tối ưu thời gian sống của trạm yếu nhất, không tính số người phụ thuộc vào trạm;
  - coi đường truyền dẫn luôn sống và không có hậu cần.
- **Công trình hậu cần** (NTT 2024; EJOR 2024) tối ưu xe chở điện hoặc máy phát nhưng chỉ đếm số trạm sập, không điều chỉnh mạng vô tuyến.
- **Ở miền núi Việt Nam**, nhiều trạm là nguồn sóng duy nhất của cả một bản. Sai một quyết định là mất trắng một bản. Không có dữ liệu mở về vị trí trạm ở vùng núi (OpenCelliD không có cell nào trong khu vực nghiên cứu).

## 4. Giải pháp và kiến trúc (≤ 0,75 trang, kèm 1 sơ đồ)

Bốn khối (sơ đồ: thiết bị → vô tuyến/mạng → biên/đám mây → ứng dụng):

- **K1. Bản đồ phụ thuộc.** Tính vùng phủ theo địa hình (DEM 30 m, mô hình Hata + nhiễu xạ cạnh dao ITU-R P.526) cho từng trạm của từng nhà mạng. Nhân với dân số 100 m để biết **thôn nào chỉ còn sống nhờ trạm nào**. Dùng trước mùa bão và khi có dự báo.
- **K2. Bộ lập lịch luân phiên liên nhà mạng** (chạy ở trung tâm, 15 phút một lần). Chọn trạm bật, chế độ năng lượng (tắt lớp 5G, giữ một sóng mang 4G băng thấp) và nhà mạng làm "chủ" cho roaming. Có hai mục tiêu cho người điều hành chọn:
  - (a) tối đa dân-giờ có liên lạc;
  - (b) không để thôn nào bị cô lập quá 24 giờ, bằng cách chia khung giờ có sóng.

  Vòng 2 bổ sung lộ trình thuyền, xe chở xăng và máy phát trên mạng đường thật, loại các đoạn sạt lở.
- **K3. "Mắt AI" tại trạm** (Raspberry Pi 5 + Hailo-8L):
  - camera ước lượng mực nước so với tủ thiết bị, kiểm tra lối tiếp cận, đọc đồng hồ nhiên liệu máy phát;
  - dự báo trạm còn sống bao lâu và gửi bản tin vài trăm byte thay vì video;
  - tự chạy theo kế hoạch đã nạp sẵn khi mất kết nối với trung tâm;
  - đo cả điện năng của chính AI, vì trạm đang sống bằng ắc quy.
- **K4. Bảng điều hành:** cho kỹ sư nhà mạng (đề xuất kèm lý do, nút duyệt) và cho xã (bản đồ thôn còn sóng, lịch có sóng, trạm kiên cố để dân đến sạc pin).

**Giả định về hỗ trợ của nhà mạng:**
- Đọc được trạng thái điện và ắc quy của trạm, đặt được trạng thái lớp và sóng mang qua hệ thống quản lý hoặc giao diện O-RAN (E2, A1).
- Roaming khẩn cấp đã có sẵn theo Thông tư 14/2025.
- AI chỉ đề xuất; kỹ sư duyệt; luật an toàn cứng luôn giữ lớp phủ cho cuộc gọi khẩn cấp.

## 5. Vai trò của 5G và phương án kết nối (≤ 0,75 trang)

**Chỉ tiêu đo được:**
- % dân-giờ có liên lạc trong 72 giờ;
- số người mất liên lạc liên tục quá 24 giờ;
- thời gian quay lại 90% dân có sóng;
- Wh mỗi trạm theo chế độ;
- J mỗi lần suy luận của "mắt AI".

**Giá trị bổ sung của 5G (có cơ sở, không mặc định):**
- Trạm 5G tiêu thụ khoảng 2,5–3,5 lần trạm 4G cùng cấu hình; một khối anten AAU 64T64R tối đa khoảng 1–1,4 kW (số liệu từ hãng và nhà mạng). Khi mất điện, **lớp 5G là thứ đốt ắc quy nhanh nhất**. Vì thế điều khiển riêng lớp 5G là đòn bẩy lớn nhất.
- **Kết quả mô phỏng:** luân phiên chỉ tắt lớp 5G hơn luân phiên bật tắt nguyên trạm 7,5% dân-giờ, và giảm người mất liên lạc quá 24 giờ từ 21.289 xuống 8.191. Lợi ích dương ở mọi trường hợp độ nhạy (+2,7% đến +11,3%).
- 5G NR có bộ tính năng tiết kiệm năng lượng chuẩn hóa ở Release 18 (cell DTX/DRX, thích nghi không gian và công suất). Kiến trúc mở O-RAN cho phép một bộ điều phối trung lập, liên nhà mạng, ra lệnh cho trạm.

**So sánh với phương án khác:**
- Mạng 4G thuần chỉ cho bật tắt sóng mang.
- Wi-Fi, NB-IoT không thay được vai trò phủ sóng diện rộng cho cuộc gọi.
- Vệ tinh (Điều 6.2, Thông tư 14/2025) là lớp dự phòng cho vùng truyền dẫn chết hẳn. Sóng Sống chỉ ra chính xác các vùng đó.

**Giả định và dự phòng:**
- Không giả định slicing hay QoS bảo đảm trên mạng công cộng.
- Tính năng tiết kiệm năng lượng 5G (NES) **chưa** được tính vào kết quả vòng 1. Trong mô hình hiện tại, khi chỉ cần liên lạc khẩn cấp thì tắt hẳn lớp 5G tốt hơn. NES chỉ có giá trị khi 5G là lớp phủ duy nhất hoặc khi cần dung lượng, và sẽ được kiểm chứng ở vòng 2.
- Trạm chưa hỗ trợ điều khiển theo lớp thì rơi về luân phiên nguyên trạm.

## 6. Tác động và tính khả thi (≤ 0,5 trang)

**Kết quả kiểm chứng ban đầu** (khu vực huyện Bảo Yên cũ, Lào Cai; 168.095 dân; 130 trạm tổng hợp của 3 nhà mạng; 50 kịch bản mất điện kiểu Yagi, 72 giờ):

| Cách vận hành | % dân-giờ có liên lạc | Người mất liên lạc liên tục > 24 h |
|---|---|---|
| Mỗi trạm tự chạy tới cạn (thực tế khi không phối hợp) | 74,0 | 34.342 |
| Luân phiên bằng tay giữa các nhà mạng, tắt lớp 5G | 88,1 | 8.191 |
| Sóng Sống, mục tiêu (a): nhiều dân-giờ nhất | **91,3** | 8.143 |
| Sóng Sống, mục tiêu (b): không ai bị cô lập | 86,8 | **0** |

- Với mục tiêu (b), **không ai mất liên lạc quá 24 giờ ở cả 7 phép thử độ nhạy** (công suất, ắc quy, mô hình truyền sóng), đổi lại giảm 0,5–2,9% dân-giờ.
- Kết quả là mô phỏng với trạm tổng hợp, không phải số liệu thực địa.

**Khả thi:**
- Không cần thêm tần số hay trạm mới; chỉ phối hợp những cơ chế luật đã cho phép (roaming, trạm kiên cố).
- Chi phí chính là phần mềm và tích hợp với hệ thống quản lý của nhà mạng.
- Cùng hệ thống có thể dùng để tiết kiệm điện ngày thường, tạo lý do kinh tế cho nhà mạng.

**Rủi ro:**
- Dữ liệu trạm thật là bí mật kinh doanh.
- Nhà mạng có thể chưa cho bên ngoài điều khiển trạm, nên chạy ở chế độ "đề xuất để duyệt".

**Đối tác tiềm năng:** Viettel, VNPT, MobiFone, Cục Viễn thông, Sở KH&CN các tỉnh miền núi.

## 7. Kế hoạch kiểm chứng tiếp theo, 30–90 ngày (≤ 0,5 trang)

- **0–30 ngày:**
  - thay trạm tổng hợp bằng dữ liệu trạm ẩn danh (xin nhà mạng tài trợ), hoặc phân tích độ nhạy theo mật độ trạm;
  - thêm hậu cần xăng, máy phát trên mạng đường thật;
  - tái dựng thêm lũ Thái Nguyên 10/2025 và bão Wipha (Thanh Hóa 7/2025), nơi đã luân phiên bằng tay.
- **30–60 ngày:**
  - dựng mạng 5G bằng phần mềm (Open5GS + srsRAN/OAI, nối qua ZeroMQ, **không phát sóng**) với bộ điều khiển O-RAN, để chứng minh lệnh điều phối áp được lên trạm;
  - đo J mỗi lần suy luận của "mắt AI" trên Pi 5 + Hailo-8L, đối chiếu Jetson AGX Orin.
- **60–90 ngày:**
  - trạm mini có ắc quy thật để trình diễn rút điện lưới và nước dâng;
  - kiểm chứng NES với mô hình nhu cầu dung lượng.
- **Chỉ tiêu:** dân-giờ, người cô lập > 24 h, lít nhiên liệu mỗi dân-giờ, J mỗi lần suy luận.
- **Hỗ trợ cần:** dữ liệu trạm ẩn danh, góp ý của kỹ sư ứng cứu thông tin, hướng dẫn của Cục Tần số nếu có thử nghiệm phát sóng.

## 8. Minh chứng và đóng góp của đội (≤ 0,4 trang)

- **Mã nguồn và kết quả tái lập:** github.com/justasillyboy/REVWIC2026_TelcoAlive. Một lệnh chạy lại toàn bộ bảng kết quả: `uv run songsong run --config configs/baoyen_yagi.yaml`.
- **Video 2–3 phút:** [link, quyền xem: ai có link].
- **Hình:** bản đồ phụ thuộc; đường dân số có liên lạc theo thời gian của các cách vận hành.

| Thành viên | Nhiệm vụ và đóng góp |
|---|---|
| Đỗ Minh Hiển | Kiến trúc, mô phỏng vùng phủ và bộ lập lịch, AI biên trên Pi 5 + Hailo-8L |
| [đội điền] | Phỏng vấn người dùng, tác động, hồ sơ |
| [đội điền] | Dữ liệu GIS, kiểm tra mô hình |

## 9. Tuyên bố trách nhiệm và quyền (≤ 0,35 trang)

- **Dữ liệu:**
  - WorldPop 2020 (CC BY 4.0), Copernicus DEM GLO-30, OpenCelliD (CC BY-SA 4.0), OpenStreetMap (ODbL) nếu dùng;
  - vị trí trạm vùng núi, công suất và ắc quy là **tổng hợp hoặc giả định**, ghi rõ trong repo.
- **Không dùng dữ liệu cá nhân.** Hệ thống làm việc ở mức trạm và ô dân số 100 m.
- **Mã nguồn mở dùng:** numpy, pandas, rasterio, geopandas, scikit-learn, matplotlib.
- **Sử dụng AI:** đội dùng trợ lý AI (Claude) để hỗ trợ tra cứu tài liệu, lập trình và soạn thảo; đội kiểm tra, chạy lại và giải thích được toàn bộ kết quả.
- **An toàn:**
  - AI chỉ đề xuất, kỹ sư duyệt;
  - luật cứng không bao giờ tắt lớp phủ cho cuộc gọi khẩn cấp khi còn ắc quy;
  - mục tiêu (b) chia sóng theo khung giờ, nên lịch có sóng phải được công bố cho xã và dân.
- **Tần số:** đội không phát sóng. Mọi thử nghiệm mạng 5G là phần mềm nối qua ZeroMQ.

Đội cam kết ý tưởng nguyên bản, khai báo nguồn trung thực, giải thích được sản phẩm và tuân thủ thể lệ; không tự ý phát sóng ngoài phạm vi được phép.
