# K3: TelcoAlive cần biết gì về từng trạm? (thí nghiệm 09/12/2026)

## Thí nghiệm 1 (`results/k3_flood/`): dự báo ngập, kết quả âm

- **Thiết lập:** 26/130 trạm đáy thung lũng, mỗi kịch bản trung bình 12,5 trạm ngập.
- **Kết quả:**
  - v1 biết trước giờ nước tới thiết bị: 83,82% dân-giờ, bằng đúng v1 không biết;
  - người tối > 24 h: 12.479, so với 12.032 khi không biết (nhiều hơn);
  - thắng 20/50 kịch bản.
- **Kết luận:** dự đoán (+0,3 đến +2%) **sai**. Biết trước trạm sắp ngập không đổi được lịch đủ để có lợi. Không dò lại tham số.
- **Chạy lại:** `cd sim && .venv/bin/python scripts/k3_flood.py 50 ../results/k3_flood`

## Thí nghiệm 2: trung tâm thấy ắc quy thật ở bao nhiêu trạm

- **Thiết lập:**
  - Cùng 50 kịch bản vòng 1, chính sách v1.
  - Trạm có giám sát báo dung lượng ắc quy thật. Trạm không có giám sát: trung tâm giả định mức trung bình, rồi trừ dần phần điện đã ra lệnh dùng.
  - Bối cảnh: VNPT Thừa Thiên Huế đã có giám sát IoT ở 60/~400 nhà trạm (15%).

| Trạm có giám sát | Số trạm | % dân-giờ | so với B2 | người tối > 24 h |
|---|---|---|---|---|
| B2, luân phiên bằng tay | — | 82,30 | 0 | 21.012 |
| 0% | 0 | 84,36 | +2,50% | 18.214 |
| 15% ngẫu nhiên (như Huế hiện nay) | 20 | 84,63 | +2,83% | 15.157 |
| 30% ngẫu nhiên | 39 | 84,78 | +3,02% | 14.085 |
| **15% ngẫu nhiên + 15% bộ đo đặt theo Khối 1** | 40 | 84,76 | +2,99% | **9.421** |
| 100% | 130 | 84,84 | +3,09% | 10.059 |

- **So sánh ghép cặp** (cùng kịch bản), chỉ số người tối > 24 h, bootstrap 4.000 lần:
  - 0% so với 100%: **+8.155** người (CI 95%: 6.918–9.465), tệ hơn ở 50/50 kịch bản;
  - đặt theo Khối 1 so với 30% ngẫu nhiên: **−4.665** (CI −6.129 đến −3.183), tốt hơn ở 41/50 kịch bản;
  - đặt theo Khối 1 so với 100%: −638 (CI −1.510 đến +212), **không phân biệt được**.
- **Dự đoán ghi trước khi chạy, so với kết quả:**

  | Dự đoán | Kết quả |
  |---|---|
  | P1. Dân-giờ tăng theo độ phủ giám sát, chênh 1–4% | Thứ tự đúng nhưng chênh chỉ 0,6%: **sai về độ lớn**. Tác động thật nằm ở số người bị cô lập, không ở dân-giờ. |
  | P2. Bộ đo đặt theo Khối 1 hơn đặt ngẫu nhiên | Về dân-giờ: **sai**, ngang nhau, 26/50 kịch bản. Về người bị cô lập: **đúng, rõ**. |
  | P3. Mọi phương án đều hơn B2 | **Đúng.** |

- **Đọc kết quả:**
  - Khi không biết ắc quy còn bao nhiêu, bộ lập lịch vẫn giữ được dân-giờ, nhưng xếp sai lượt nên bỏ quên những thôn chỉ có một trạm.
  - Chỉ cần biết đúng ắc quy ở khoảng 40 trạm mà Khối 1 chỉ ra là đủ.
  - Vì vậy K3 không phải "camera ở mọi trạm". K3 là: đọc giám sát nhà trạm sẵn có, cộng bộ đo rẻ ở đúng những trạm Khối 1 chọn.
- **Giới hạn:**
  - một bố trí trạm tổng hợp;
  - mô hình ước lượng mù là đơn giản (trừ dần theo lệnh);
  - giám sát được coi là chính xác tuyệt đối.
- **Chạy lại:** `cd sim && .venv/bin/python scripts/k3_telemetry.py 50 ../results/k3_telemetry`, khoảng 1 phút.
