# Sóng Sống: điều phối phát sóng luân phiên liên nhà mạng khi thiên tai cắt điện

Bản thiết kế và kế hoạch dự thi REV WIC 2026 (chủ đề 5G). Bản 2, ngày 07/12/2026.
Nguồn thể lệ: `docs/official/`. Research gốc: `docs/research-2026-12-07.md`.
Phần cứng đã chốt: Raspberry Pi 5 + Hailo-8L (AI HAT+), lấy từ dự án UAV. Jetson AGX Orin dùng làm số liệu tham chiếu.

## 1. Một câu

Khi bão lũ cắt điện lưới, các nhà mạng hiện **thỏa thuận bằng tay** việc "phát sóng luân phiên": một mạng phát, các mạng còn lại roaming sang, để tiết kiệm nhiên liệu. Sóng Sống biến việc này thành **một lịch điều phối được tối ưu và kiểm chứng được**:
- nhà mạng nào phát ở trạm nào, vào giờ nào;
- mỗi trạm 5G chạy ở chế độ năng lượng nào;
- xăng và máy phát đi đâu trước.

Mục tiêu duy nhất: **tối đa số người ở cấp thôn, xã còn liên lạc được, cho tới khi điện về.** Mỗi trạm có một "mắt AI" tại chỗ (Pi 5 + Hailo-8L) báo trạm sắp chết vì ngập nước, mất đường tiếp cận hay cạn nhiên liệu, mà không cần gửi video.

## 2. Vì sao đây không phải ý tưởng thường: 5 lập luận có bằng chứng

**L1. Vấn đề đã được Nhà nước gọi tên, nhưng chưa có công cụ.**
- Thông tư 14/2025/TT-BKHCN (hiệu lực 22/09/2025), Điều 9.1.g: Cục Viễn thông chỉ đạo nhà mạng **roaming giữa các mạng khi có ít nhất một mạng mất liên lạc**. Điều 11.2.b: mỗi xã có **ít nhất một trạm kiên cố chịu rủi ro thiên tai cấp 4**.
- Bão Wipha 7/2025 tại Thanh Hóa: theo chỉ đạo của Thứ trưởng Bộ KH&CN, các nhà mạng "thỏa thuận thống nhất để **phát sóng luân phiên**; các nhà mạng còn lại roaming với nhà mạng có sóng để tiết kiệm nhiên liệu, duy trì thời gian hoạt động của máy phát điện" (Viettimes, 22/07/2025). **Không có lịch, không có con số, không có công cụ.** Đây là khoảng trống.
- Hội nghị phòng chống thiên tai của Bộ KH&CN ngày 05/11/2026: yêu cầu **"xác định rõ xã, thôn nào còn sóng, không chỉ đếm trạm hỏng"**. Roaming khẩn cấp phải sẵn sàng kích hoạt trong 30 phút.
- → Thước đo của Sóng Sống (người còn liên lạc theo thôn, xã) **trùng đúng yêu cầu của cơ quan quản lý**. Giải pháp không cần thêm tần số, không cần thêm trạm, chỉ phối hợp những thứ luật đã cho phép.

**L2. Thiên tai cắt điện, không phải cắt trạm. Hậu cần nhiên liệu mới là nút thắt.**
- Yagi 9/2024: 6.285 trạm tắt, phần lớn vì mất điện lưới. Hơn 3.000 trạm sống lại sau 2 ngày nhờ máy phát. Bộ phải hoãn tắt 2G một tháng (Thông tư 10/2024).
- Lũ Thái Nguyên 10/2025: Viettel dùng **khoảng 50 thuyền, xuồng để tiếp tế xăng dầu cho trạm bị cô lập**, hàng chục drone để trinh sát.
- Lũ Thanh Hóa 8/2025: nhiều trạm **ngập sâu**, kỹ thuật viên phải dùng thuyền chuyển thiết bị ra.
- → Trạm chết vì ba lý do: **cạn ắc quy, cạn nhiên liệu, ngập nước**. Cả ba dự báo được nếu có dữ liệu tại trạm.

**L3. Nghịch lý 5G biến 5G thành đòn bẩy chính.**
- Theo số liệu của hãng và nhà mạng, trạm 5G tiêu thụ khoảng **2,5–3,5 lần** trạm 4G cùng cấu hình. Một AAU 64T64R tối đa khoảng **1–1,4 kW**. Huawei ước một site 5G điển hình cần trên 11,5 kW.
- Vì vậy khi mất điện, lớp 5G đốt ắc quy nhanh nhất. Đây cũng là lớp có nhiều núm vặn tiết kiệm nhất nhờ Release 18 (cell DTX/DRX, thích nghi không gian và công suất, giảm số khối đồng bộ SSB).
- Số liệu sơ bộ trong bản nháp TR 38.864: kỹ thuật A-4 (cell DTX/DRX) cho mức tiết kiệm 0,2–71,4%, trung bình 27,7%, trên 6 nguồn. **Phải lấy bản TR cuối trước khi trích.**
- → 5G vừa là vấn đề vừa là lời giải. Đây là câu trả lời có cơ sở cho câu hỏi bắt buộc "5G mang lại giá trị gì", đúng tiêu chí được xét trước khi đồng điểm.

**L4. Đứng cùng chủ đề giám khảo thích, nhưng không đụng hàng.**
- VEDC 2026 cũng do REV tổ chức. Giải Nhất là phao cứu hộ Edge AI tìm nạn nhân lũ; EdgeAI-Rescue (Học viện Kỹ thuật Quân sự) giành giải Sáng tạo. Hồ sơ mẫu của WIC là FloodSafe 5G.
- → Năm nay nhiều đội sẽ làm thiết bị cứu hộ, và tất cả đều giả định còn sóng. Sóng Sống làm tầng bên dưới: giữ cho còn sóng.
- Lợi thế riêng: Hiển từng có giải VEDC, nên biết gu chấm của REV. Ba nhà mạng đều là nhà tài trợ, và một giải pháp trung lập liên nhà mạng có lợi cho cả ba.

**L5. Khoảng trống học thuật thật, xem mục 3.**
- Không công trình nào ghép cả năm thứ: (i) lịch luân phiên liên nhà mạng theo thời gian; (ii) núm vặn năng lượng 5G; (iii) hậu cần nhiên liệu và máy phát trên đường bị sạt; (iv) thước đo dân số theo địa hình; (v) cảm nhận tại trạm bằng AI biên có tính chi phí năng lượng của chính nó.
- Tôi không tìm thấy tài liệu công khai nào về tính năng như vậy của Huawei, Ericsson hay Nokia. Cần hỏi thêm kỹ sư nhà mạng để chắc chắn.

## 3. Công trình gần nhất và điểm nghẽn

| Công trình | Làm gì | Thiếu gì so với Sóng Sống |
|---|---|---|
| **MSRC**, Jokar, Martiny, Meo, PoliTo, PerCom-W 2026 (đã đọc toàn văn) | 19 trạm, 4 chế độ, V2G. MILP Gurobi mỗi 15 phút, chân trời 6 giờ. Sống 5 giờ so với 2,5 giờ. | Lưới đô thị lục giác 500 m; một nhà mạng; mục tiêu là trạm yếu nhất, không tính người; coi truyền dẫn luôn sống; không hậu cần; mô hình công suất tuyến tính (tác giả tự nhận); chỉ Python. |
| **Survivor-hub**, Jokar, Vallero, Renga, Meo, MSWiM 2026 | Chọn trạm gia cố ắc quy, **đa nhà mạng**, CVaR, dữ liệu trạm thật ở Turin. | Quy hoạch tĩnh, chọn một lần. Không có lịch luân phiên theo giờ, không điều khiển thật, không nhiên liệu, đô thị. |
| **Microgrid RAN**, Vallero, Meo, Brozzo Doda, Computer Networks 2026 | Trạm nối cáp điện, có PV; mất điện thật ở Turin, trung vị dưới 40 phút. | Mất điện ngắn, khác hẳn sau bão; cần kéo cáp. |
| **EVRP-EPS**, Kikuta et al., NTT, arXiv 2404.02448 | RL định tuyến xe điện cấp điện cho 33–46 trạm thật. | Chỉ đếm số trạm sập, không tính người; không điều chỉnh vô tuyến; khoảng cách Euclid. |
| **Generator distribution**, Qin et al., EJOR 2024 | Branch-and-price-and-cut: lịch giao và nhận máy phát theo ắc quy trạm. | Thuần hậu cần, không vô tuyến, không dân số, không địa hình. |
| Bằng sáng chế DISH US 12,477,459 B2 | Trạm chạy ắc quy báo cloud để giảm kênh. | Phụ thuộc cloud, một nhà mạng. |

## 4. Giải pháp: 4 khối

**K1. Bản đồ phụ thuộc: "thôn nào chỉ còn sống nhờ trạm nào"** (chạy trước mùa bão và khi có dự báo)
- Tính vùng phủ theo địa hình từ DEM SRTM 30 m, theo từng nhà mạng và từng lớp 4G/5G. Nhân với dân số WorldPop 100 m, gán vào thôn, xã.
- Tính cây truyền dẫn để biết trạm nào là nút cha. Đánh dấu trạm kiên cố cấp 4.
- Kết hợp dự báo đường bão và bản đồ nguy cơ sạt lở, ngập lụt, xếp hạng trạm và đề xuất đặt sẵn máy phát, nhiên liệu.

**K2. Bộ lập lịch luân phiên liên nhà mạng** (ở trung tâm, chạy lại mỗi 15–30 phút)
- Biến quyết định:
  - trạm nào của nhà mạng nào bật, ở chế độ năng lượng nào (lớp 5G ngủ, NES, chỉ băng thấp, tắt hẳn);
  - mạng nào làm "chủ" cho roaming tại từng vùng;
  - lộ trình thuyền hoặc xe chở nhiên liệu, máy phát trên mạng đường OSM, loại các đoạn bị sạt.
- Mục tiêu: **dân-giờ còn liên lạc theo thôn**, có trọng số cho thôn không còn trạm nào khác.
- Ràng buộc cứng:
  - không thôn nào bị bỏ trống nếu còn cách giữ;
  - trạm cha truyền dẫn phải sống thì trạm con mới có giá trị;
  - giới hạn số lần đổi trạng thái;
  - roaming chỉ kích hoạt theo đúng thể thức của Thông tư 14.
- Thuật toán: MILP với solver mã nguồn mở (HiGHS hoặc OR-Tools) cho cụm vừa; heuristic tham lam cộng tìm kiếm cục bộ cho cụm lớn. So sánh với lời giải tối ưu ở cụm nhỏ để biết độ lệch.

**K3. "Mắt AI" tại trạm** (Pi 5 + Hailo-8L, chạy ở biên vì truyền dẫn có thể chập chờn)
- **Thị giác (Hailo-8L):** một camera nhìn tủ thiết bị và nền trạm.
  - Ước lượng mực nước so với vạch ngập của tủ, để dự báo thời điểm nước tới thiết bị.
  - Nhận biết lối vào trạm còn đi được không (nước, bùn, cây đổ), để báo cho K2 lộ trình tiếp tế.
  - Đọc đồng hồ nhiên liệu cơ của máy phát cũ không có cảm biến.
- **Dự báo thời gian sống của trạm:** lấy nhỏ nhất của ba mốc: ắc quy cạn (mô hình nhỏ từ đường xả, khi không rõ tình trạng ắc quy), nhiên liệu cạn, nước tới thiết bị.
- **Gửi lên trung tâm bản tin trạng thái vài trăm byte**, không gửi video, nên đi được qua đường truyền yếu hoặc SMS.
- **Tự trị khi mất kết nối:** trạm chạy chính sách dự phòng do K2 gửi xuống từ trước. Có sàn an toàn bằng luật cứng: còn ắc quy trên ngưỡng thì luôn giữ lớp phủ cho cuộc gọi khẩn cấp.
- **Đóng góp riêng của Hiển:** chính "mắt AI" cũng tiêu điện của trạm đang hấp hối. Đo năng lượng mỗi lần suy luận trên Pi 5 + Hailo-8L (đối chiếu Orin), rồi cho bộ điều khiển tự chọn tần suất nhìn: nhìn dày khi nước lên nhanh, ngủ khi ổn định. Đây là luận điểm "bộ điều khiển cũng tiêu ngân sách" đặt vào bối cảnh sống còn.

**K4. Hai bảng điều hành**
- Kỹ sư vận hành của từng nhà mạng: lịch luân phiên đề xuất, lý do, nút duyệt.
- Ban chỉ huy phòng chống thiên tai xã: bản đồ **"thôn nào còn sóng trong X giờ tới"**, nơi cần đưa điện thoại vệ tinh, danh sách trạm cấp 4 để dân tới sạc pin.

## 5. Vai trò của 5G: trả lời 3 câu hỏi bắt buộc

- **(a) Chỉ tiêu đo được:**
  - dân-giờ còn liên lạc trong 72 giờ;
  - số người mất liên lạc hoàn toàn quá 24 giờ;
  - lít nhiên liệu cho mỗi dân-giờ;
  - Wh mỗi trạm theo chế độ;
  - độ trễ và năng lượng của mỗi quyết định ở biên;
  - sai số dự báo thời gian sống của trạm.
- **(b) Giá trị bổ sung của 5G:**
  - Lớp 5G là tải lớn nhất (L3), nên các núm vặn NES của NR là đòn bẩy lớn nhất.
  - Giao diện O-RAN (E2, A1) cho phép một bộ điều phối trung lập ra lệnh cho trạm.
  - Băng thấp 700 MHz cho phép thu về một lớp phủ rộng, ít tốn năng lượng.
  - **Đo, không mặc định:** chạy cùng thuật toán với ba tập núm vặn: (1) chỉ bật tắt trạm như hiện nay, (2) thêm bật tắt sóng mang 4G, (3) thêm NES của NR. Chênh lệch dân-giờ giữa (2) và (3) chính là giá trị của 5G.
- **(b′) Điều tự rà soát phát hiện ngày 07/12:**
  - Nếu khi mất điện chỉ còn nhu cầu liên lạc khẩn cấp và lớp phủ là 4G băng thấp, thì tắt hẳn lớp 5G luôn tốt hơn chạy 5G ở chế độ NES. Mô hình vòng 1 cho ra đúng như vậy.
  - Vì thế giá trị của 5G ở vòng 1 được đo qua **điều khiển theo lớp**: bật hoặc tắt nguyên trạm (B2-site), so với tắt riêng lớp 5G (B2). Hai lý do: lớp 5G là tải lớn nhất, và giao diện O-RAN cho phép điều khiển từng lớp.
  - NES chỉ có giá trị ở ba trường hợp, cần kiểm chứng ở vòng 2 bằng mô hình nhu cầu:
    1. trạm mà 5G là lớp phủ duy nhất (NR 700 MHz, 5G SA);
    2. điểm sơ tán hoặc trạm y tế cần dung lượng (gọi video với bác sĩ, gửi ảnh hiện trường);
    3. khi lưới điện về từng phần.
  - Không được viết trong hồ sơ rằng "NES kéo dài thời gian sống X%" khi chưa có kết quả đo.
- **(c) Dự phòng:**
  - Trạm chưa hỗ trợ NES thì rơi về tập (2).
  - Truyền dẫn chết hẳn thì không cứu được, hệ thống chỉ ra vùng đó cho ban chỉ huy đưa thiết bị vệ tinh tới.
  - Không giả định slicing hay QoS. Roaming và ưu tiên cuộc gọi khẩn cấp là cơ chế đã có, ghi rõ là giả định phụ thuộc nhà mạng.

## 6. Đóng vai giám khảo khó tính

| Câu hỏi tấn công | Trả lời |
|---|---|
| "Nhà mạng đã luân phiên bằng tay rồi, cần gì các bạn?" | Đúng, và đó là bằng chứng nhu cầu. Làm bằng tay không có lịch, không đo được bao nhiêu người còn sóng, không phối hợp với hậu cần nhiên liệu. Sóng Sống so trực tiếp với đối chứng "luân phiên bằng tay" (B2 trong mục 8). |
| "Hãng thiết bị đã có tính năng tiết kiệm ắc quy rồi." | Tính năng của hãng, nếu có, chỉ chạy trong một trạm của một nhà mạng. Bài toán ở đây là **liên trạm, liên nhà mạng, có hậu cần**, nên cần một bộ điều phối trung lập. Sẽ kiểm chứng qua phỏng vấn kỹ sư. |
| "Vùng núi làm gì có 5G mà nói núm vặn 5G?" | Đúng một phần. Vì thế giá trị của 5G được đo riêng chứ không gán. Thôn chỉ có 4G vẫn được lợi từ luân phiên và hậu cần. 5G phủ trên 90% dân số và đang lan về vùng ven, VNPT có 700 MHz từ giữa 2026, nên phần 5G tăng dần theo thời gian. |
| "Dữ liệu trạm của các bạn có thật không?" | OpenCelliD (vị trí 4G thật, tổng hợp cho 5G), dân số và địa hình thật, kịch bản bão tái dựng từ báo cáo chính thức. Có phân tích độ nhạy. Xin dữ liệu ẩn danh từ nhà tài trợ ở vòng 2. |
| "Camera ở trạm có phải để trang trí?" | Ngập trạm là nguyên nhân chết có thật (Thanh Hóa 8/2025). Camera chỉ gửi vài trăm byte và tự điều tần suất để không ăn ắc quy. Sẽ báo số đo năng lượng thật, kể cả trường hợp camera **không** đáng chi phí. |
| "Sinh viên thì thí điểm ở đâu?" | Lộ trình: bản sao số → chạy song song bóng (shadow mode) trên dữ liệu thật của một nhà mạng tài trợ ở một huyện → diễn tập phòng chống thiên tai hằng năm mà Thông tư 14 đã yêu cầu. |
| "AI ở đâu, hay chỉ là tối ưu?" | AI có mặt ở chỗ nó hơn luật cứng: thị giác tại trạm, dự báo thời gian sống từ đường xả ắc quy, chính sách gọn chạy được ở biên khi mất kết nối. Tối ưu là phần lõi, nói thẳng như vậy. |

## 7. Phần cứng và demo

Thể lệ không bắt buộc phần cứng. Mô phỏng "không mặc định thấp điểm hơn phần cứng" nếu có số đo và tái lập được. Cấm tự phát sóng.

| Lớp | Thành phần | Vai trò |
|---|---|---|
| Trạm mini vật lý | Pi 5 + Hailo-8L + camera; ắc quy 12 V nhỏ; mạch đo dòng INA; tải giả lập công suất trạm theo tỉ lệ; mô hình tủ thiết bị có vạch nước | Trình diễn trực tiếp: rút điện lưới, đổ nước dâng vào mô hình, giám khảo xem dự báo thời gian sống thay đổi và bản tin gửi lên. |
| Mạng 5G thật bằng phần mềm | Open5GS + srsRAN Project hoặc OAI gNB + UE giả lập qua ZeroMQ; RIC (FlexRIC hoặc O-RAN SC) + xApp | Chứng minh lệnh điều phối áp được lên trạm theo chuẩn mở. Không phát sóng nên hợp pháp. |
| Bản sao số | Python: địa hình, dân số, trạm theo nhà mạng, truyền dẫn, công suất 4G/5G, ắc quy, nhiên liệu, đường | Monte Carlo hàng trăm kịch bản, tái lập bằng một lệnh. |
| Tham chiếu | Jetson AGX Orin | So năng lượng và độ trễ suy luận với Pi 5 + Hailo-8L. |
| Bảng điều hành | Web | Video vòng 1 và trình diễn. |

Đã có sẵn từ dự án UAV: Pi 5, pipeline biên dịch mô hình cho Hailo, quy trình đo trên thiết bị thật. Cần chuyển từ Hailo-10H (AI HAT+2 đang dùng tạm) sang **Hailo-8L**, tức biên dịch lại mô hình cho đúng chip.

## 8. Đánh giá

- **Kịch bản:**
  - Yagi tại một huyện Lào Cai (Bảo Yên);
  - lũ 10/2025 tại Thái Nguyên (có số liệu thuyền tiếp tế);
  - Wipha 7/2025 tại Thanh Hóa (đúng nơi đã luân phiên bằng tay).
- **Đối chứng:**
  - B0: mỗi trạm tự chạy tới cạn;
  - B1: luật tĩnh, tắt 5G giữ 4G;
  - B2: **luân phiên bằng tay** theo nhà mạng, lịch đều;
  - B3: logic MSRC (một nhà mạng, mục tiêu trạm yếu nhất);
  - B4: tiếp tế theo thứ tự gần nhất.
- **Chỉ tiêu chính:** dân-giờ còn liên lạc trong 72 giờ; số người mất liên lạc quá 24 giờ; lít nhiên liệu cho mỗi dân-giờ.
- **Chỉ tiêu phụ:** độ nhạy với sai số dự báo; số lần đổi trạng thái; năng lượng của "mắt AI"; độ chính xác ước lượng mực nước.
- **Tái lập:** repo công khai, hạt giống cố định, một lệnh chạy lại toàn bộ bảng kết quả.

## 9. Kế hoạch

| Giai đoạn | Việc | Đầu ra |
|---|---|---|
| 07–14/12 | Lấy dữ liệu (OpenCelliD MCC 452, WorldPop, SRTM, OSM, IBTrACS); đọc toàn văn Thông tư 14 và TR 38.864 bản cuối | Gói dữ liệu một huyện |
| 15–28/12 | PoC vòng 1: bản đồ phụ thuộc K1 cho một huyện, so B0 với B2 với lập lịch tham lam; một con số dân-giờ đầu tiên; ảnh demo camera nhìn mực nước trên Pi 5 + Hailo-8L | Thuyết minh 5 trang (WIC-02), video 2–3 phút. **Nộp trước 29/12.** |
| 12/01–26/02 | Phỏng vấn 2–3 kỹ sư nhà mạng và 1 cán bộ phòng chống thiên tai xã (vòng 1 dùng bằng chứng công khai); K2 đầy đủ với hậu cần; 5G phần mềm + RIC + xApp; K3 trên Pi 5 + Hailo-8L, đo năng lượng, đối chiếu Orin; Monte Carlo đủ đối chứng | Báo cáo WIC-03, bảng chỉ tiêu; bán kết trực tuyến 27/02 |
| 04–27/03 | Trạm mini vật lý; kịch bản 10 phút có rút điện và dâng nước; video dự phòng | Báo cáo WIC-04; chung kết 27/03 |

## 10. Rủi ro

| Rủi ro | Cách giảm |
|---|---|
| Một hãng hoặc nhà mạng đã có công cụ tương tự nội bộ | Hỏi thẳng khi phỏng vấn trước bán kết. Nếu có, định vị lại là lớp trung lập liên nhà mạng cho Cục Viễn thông và Sở KH&CN. |
| Số liệu công suất NES chỉ có từ bản nháp | Lấy TR 38.864 bản cuối, báo dải giá trị và phân tích độ nhạy. |
| Ước lượng mực nước bằng camera kém khi mưa hoặc đêm | Đèn hồng ngoại, vạch tham chiếu cố định; báo độ chính xác thật kể cả khi kém; có phương án cảm biến phao rẻ làm đối chứng. |
| Dựng 5G phần mềm và RIC mất thời gian | Giữ ở mức chứng minh tích hợp; phần đo chính nằm ở bản sao số và trạm mini. |
| Tết cắt ngang vòng 2 | Chốt K1, K2 lõi trước 25/01. |

## 11. Để người thực hiện tự quyết

- srsRAN hay OAI, FlexRIC hay O-RAN SC: thử nhanh, lấy cái dựng được.
- Mô hình truyền sóng (ITU-R P.1812 hoặc Longley-Rice) và độ phân giải lưới.
- Mô hình thị giác cụ thể cho mực nước (phân đoạn hay phát hiện vạch), miễn biên dịch được cho Hailo-8L.
