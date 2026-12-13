# K5: đặt thiết bị dự phòng vật lý ở đâu trước mùa bão (13/12/2026)

Mã: `sim/scripts/k5_diagnose.py`, `sim/scripts/k5_backup.py`. Dự đoán ghi trước và nhật ký phát triển nằm trong docstring của `k5_backup.py`, commit trước khi chạy hạt giống giữ riêng.

Chỉ tiêu: số người sống trong thôn mất kênh cứu hộ liên tục quá 24 giờ (s = 0,10, m = 0,8; xem `rescue.py`). Lịch phát sóng là TelcoAlive v3. Hai tình huống: C1 (cây viba) và C8 (mọi rủi ro cùng lúc).

## Chẩn đoán (hạt giống phát triển 1–50, `diagnose_dev.csv`)

- **C1:** 5.708 người mỗi kịch bản. Giờ mất kênh chia theo nguyên nhân: đứt chuỗi viba 42%, trạm cạn ắc quy 21%, trạm còn chạy được nhưng không được xếp lịch 38%. **5 thôn chiếm khoảng 72%**, phần lớn chỉ có 1 trạm phủ sóng.
- **C8:** 73.164 người, trải rộng hơn: viba 46%, cạn ắc quy 19%, không được xếp lịch 36%.

## Kết quả trên 50 hạt giống giữ riêng (101–150), chạy một lần

`runs_k5_holdout.csv`. Bảng dưới là phần trăm giảm số người mất kênh quá 24 giờ, so với chỉ dùng v3: C1 là 6.878 người, C8 là 72.846 người.

| Thiết bị, cách đặt | C1, K = 3 | 5 | 10 | C8, K = 3 | 5 | 10 |
|---|---|---|---|---|---|---|
| Vệ tinh, **TelcoAlive** | **47,7** | **59,1** | **67,9** | 7,1 | 20,6 | 51,0 |
| Vệ tinh, thôn đông dân nhất | 0,0 | 0,0 | 4,7 | 25,7 | 35,3 | 56,3 |
| Vệ tinh, thôn chỉ có 1 trạm | 9,5 | 39,9 | 61,2 | 11,5 | 15,8 | 19,0 |
| Vệ tinh, ngẫu nhiên (20 lần) | 6,6 | 12,6 | 20,9 | 5,4 | 8,2 | 18,2 |
| Ắc quy thêm, TelcoAlive | −1,0 | −11,9 | −4,6 | 4,0 | 6,1 | 8,7 |
| Ắc quy thêm, trạm phủ nhiều dân nhất | 7,4 | 6,1 | 7,6 | 6,9 | 8,0 | 8,7 |
| Ắc quy thêm, ngẫu nhiên (5 lần) | −0,4 | 1,7 | 8,9 | 2,3 | 5,1 | 7,7 |

Đầu cuối vệ tinh là bộ đầu cuối LEO hoặc VSAT có nguồn riêng, đặt tại thôn, giữ kênh cứu hộ suốt 72 giờ (giả định). Ắc quy thêm là +6.720 Wh dùng được tại trạm.

## Đối chiếu dự đoán

- **Q1 ✓.** C1, 5 đầu cuối theo TelcoAlive giảm 59,1% (cần ≥ 50%); đặt ở thôn đông dân nhất giảm 0% (cần < 15%).
- **Q2 ✗.**
  - Ở C8, đặt ở thôn đông dân nhất hơn TelcoAlive ở mọi K.
  - Ắc quy đặt theo TelcoAlive thua cách đặt theo dân và cách đặt ngẫu nhiên.
- **Q3 ✓.** C8, 10 đầu cuối theo TelcoAlive giảm 51,0% (cần ≥ 20%).
- **Q4 ✓.** 10 ắc quy giảm tối đa 8,7%; 10 đầu cuối giảm 67,9% (C1) và 51,0% (C8).
- **Q5 gần đúng.** Các dấu giữ nguyên, trừ ắc quy theo TelcoAlive ở C1 với K = 10: +4,8% ở hạt giống phát triển, −4,6% ở hạt giống giữ riêng.

## Đọc kết quả

- **Đầu cuối vệ tinh là phương án dự phòng đúng; ắc quy thêm thì không.** 42–46% số giờ mất kênh là do đứt viba, và ắc quy không sửa được đường viba.
- **Ắc quy thêm đôi khi còn làm tệ hơn.** Có thể là do bộ điều tiết của v3 tính ngân sách theo tổng năng lượng còn lại: thêm ắc quy ở một trạm làm v3 tiêu nhanh hơn ở các trạm khác. Đây là điểm yếu của v3, đã ghi để sửa ở vòng 2, chưa kiểm chứng.
- **Không có cách đặt nào thắng mọi tình huống.**
  - Với 10 đầu cuối, cách của TelcoAlive đạt 68% ở C1 và 51% ở C8.
  - Đặt ở thôn đông dân nhất đạt 5% ở C1 và 56% ở C8.
  - Kế hoạch cân bằng giữa các tình huống đáng tin hơn đặt theo dân số, vì cách đặt theo dân số gần như vô dụng khi chỉ có đứt viba.
- **Trạm y tế (17 trạm có sóng ngày thường).** Trung bình mỗi kịch bản có 4,1 trạm có ít hơn 24 giờ có sóng trong 72 giờ; trạm tệ nhất chỉ có 7,7 giờ. Phần đặt đầu cuối riêng cho trạm y tế (ghi trong docstring) **chưa làm**.
- Đây là mô phỏng với trạm và cây viba tổng hợp. Giả định đầu cuối vệ tinh có đủ nguồn cho 72 giờ chưa được kiểm chứng.
