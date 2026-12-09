# Kiểm thử áp lực vùng núi (09/12/2026)

Câu hỏi: kết quả vòng 1 còn đứng không khi thiên tai ở vùng núi gây thêm nhiều kiểu hỏng ngoài mất điện lưới?

- **Thiết kế, dự đoán và nhật ký phát triển** được ghi trong `sim/scripts/stress_mountain.py` trước khi chạy bộ kịch bản giữ riêng.
- **Hai bộ kịch bản:** seed 1–50 dùng để phát triển; seed 101–150 giữ riêng, chạy **một lần** sau khi đã đóng băng v3.
- **Chạy lại:** `cd sim && .venv/bin/python scripts/stress_mountain.py holdout ../results/stress` (khoảng 2,5 phút). Độ nhạy: `scripts/stress_relay_sensitivity.py`.

## 9 tình huống

| | Thêm vào mô hình vòng 1 |
|---|---|
| C0 | Không thêm gì: mô hình vòng 1 |
| C1 | **Truyền dẫn viba theo cây.** Mỗi nhà mạng có một cây, gốc ở trạm kiên cố (điểm cáp quang): 24 trạm gốc, sâu tối đa 11 chặng, trung bình 2,7 chặng. Trạm chỉ phục vụ được khi mọi trạm phía trên đều đang phát. |
| C2 | C1 + sạt lở phá trạm trên sườn dốc: 39 trạm dốc nhất (≥ phân vị 70), mỗi trạm có 25% khả năng bị phá trong khoảng 2–30 giờ |
| C3 | C1 + ngập trạm đáy thung lũng: 26 trạm, xác suất 50% |
| C4 | C1 + mất điện dài: điện lưới về sau 48–168 giờ |
| C5 | C1 + đường bị cắt: máy phát chỉ tới được 10% số trạm, sau 24–72 giờ |
| C6 | C1 + ắc quy cũ: chỉ còn 40–100% dung lượng khả dụng |
| C7 | C1 + bão quét từ đông sang tây: mất điện lần lượt trong 12 giờ |
| C8 | Cả C1 đến C7 cùng lúc |

## Kết quả trên kịch bản giữ riêng (seed 101–150)

Dân-giờ có liên lạc so với B2 (luân phiên bằng tay):

| Tình huống | v1 (vòng 1) | v1 + biết cây | **v3** | v3 thắng B2 |
|---|---|---|---|---|
| C0 vòng 1 | +3,0% | −4,5% | **+2,8%** | 50/50 kịch bản |
| C1 truyền dẫn | −10,2% | −2,3% | **+11,9%** | 50/50 |
| C2 + sạt lở | −10,3% | −2,4% | **+10,8%** | 50/50 |
| C3 + ngập | −10,3% | −2,6% | **+10,8%** | 50/50 |
| C4 + mất điện dài | −14,3% | −3,6% | **+21,7%** | 50/50 |
| C5 + không máy phát | −10,5% | −2,3% | **+10,8%** | 50/50 |
| C6 + ắc quy cũ | −6,8% | −0,9% | **+12,1%** | 50/50 |
| C7 + bão quét | −7,7% | −1,6% | **+10,4%** | 50/50 |
| C8 tất cả | −9,1% | −1,3% | **+16,6%** | 50/50 |

Người tối liên tục quá 24 giờ:

| Tình huống | B2 | v2 (công bằng) | **v3** |
|---|---|---|---|
| C0 | 19.742 | 324 | 7.099 |
| C1 | 46.013 | 30.414 | **18.573** |
| C4 | 97.691 | **41.923** | 63.297 |
| C8 | 114.235 | **72.145** | 99.589 |

- **v3** gồm v1, cộng ba thứ:
  - **biết cây truyền dẫn:** muốn bật một trạm thì phải bật cả các trạm phía trên nó;
  - **chế độ chỉ chuyển tiếp:** tắt vô tuyến, giữ viba, giả định 150 W thay vì 1.050 W;
  - **chi phí tính theo phần ắc quy còn lại:** để trạm gốc dùng chung không bị rút cạn trước.
- **Độ nhạy theo công suất chế độ chỉ chuyển tiếp** (kịch bản giữ riêng; v3 thắng B2 ở 50/50 kịch bản trong mọi trường hợp):

  | Công suất | C1 | C8 |
  |---|---|---|
  | 100 W | +14,7% | +18,2% |
  | 150 W | +11,9% | +16,6% |
  | 300 W | +6,7% | +10,7% |

- Kết quả vòng 1 (`results/round1`) và K3 (`results/k3_telemetry`) chạy lại vẫn giống từng byte.

## Dự đoán ghi trước, so với kết quả

| Dự đoán | Kết quả |
|---|---|
| P1. Có truyền dẫn thì v1 mù mất lợi thế, thua B2 | **Đúng:** −10,2%. Con số +3,1% của vòng 1 **không đứng vững** khi có truyền dẫn viba. |
| P2. v1 + biết cây lấy lại lợi thế, ≥ +2% ở C1 | **Sai** ở lần chạy đầu (−9%), và vẫn −2,3% sau khi sửa hai lỗi. Phải thêm chế độ chỉ chuyển tiếp (v3) mới đạt. |
| P3. Thắng B2 cả hai chỉ số ở ≥ 7/9 tình huống | **Đúng với v3:** 9/9 tình huống. |
| P4. v2 mù sụp như v1 khi có truyền dẫn | **Đúng về dân-giờ** (−13,8%). Nhưng v2 vẫn ít người bị cô lập hơn B2. |
| P5. Kịch bản giữ riêng cho cùng dấu với bộ phát triển | **Đúng:** chênh lệch không quá 0,4 điểm %. |

## Đọc kết quả một cách trung thực

- **Lỗi thiết kế lớn nhất đã tìm ra.** Bộ lập lịch vòng 1 không biết truyền dẫn. Ở vùng núi, nơi trạm nối chuỗi viba, nó sẽ **thua** luân phiên bằng tay. Hồ sơ và video không được dùng con số +3,1% như kết quả chính nữa.
- **Lợi thế thật của TelcoAlive nằm ở hai điều:**
  - biết trạm nào là mắt xích truyền dẫn (Khối 1);
  - ra lệnh theo từng lớp qua giao diện mở: tắt vô tuyến nhưng giữ viba ở trạm trung chuyển. Luân phiên bằng tay theo nhà mạng không làm được việc này.
- **Hai mục tiêu vẫn là một đường đánh đổi:**
  - v3 cho nhiều dân-giờ nhất;
  - v2 ít người bị cô lập nhất khi mất điện kéo dài, nhưng chưa biết cây truyền dẫn. Bản v2 biết cây là việc của vòng 2.

## Giới hạn

- Cây truyền dẫn là **tổng hợp** (cây ngắn nhất từ trạm kiên cố), chưa phải sơ đồ thật của nhà mạng. Cây thật có vòng ring và đường dự phòng.
- Chế độ chỉ chuyển tiếp cần trạm cho phép tắt vô tuyến mà giữ truyền dẫn. Đây là giả định phụ thuộc thiết bị, phải hỏi kỹ sư nhà mạng.
- Các mối nguy được sinh độc lập với nhau. Ngoài thực tế, sạt lở, ngập và đứt đường thường xảy ra cùng một chỗ.
- Một bố trí trạm tổng hợp (seed 0), một vùng.
