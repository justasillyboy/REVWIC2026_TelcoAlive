# E5: lớp kênh cứu hộ NR700 tinh gọn (13/12/2026): KẾT QUẢ ÂM

Thiết kế và dự đoán ghi trước: `docs/superpowers/specs/2026-12-13-telcoalive-v4-5g-rescue-layer-design.md`. Mã: `sim/src/songsong/{nrlean,rescue}.py`, `sim/src/songsong/policies/rescue.py`, `sim/scripts/e5_rescue_layer.py`.

## Mô hình công suất (3GPP TR 38.864 v18.1.0, Bảng 5.1-3, Set 2, BS loại 1)

NR700 tinh gọn / LTE900, cùng sector, tải khẩn cấp 5%:
- chỉ ngủ vi mô: 0,85;
- ngủ nhẹ được: 0,58.

Cả trạm (phần nền 300 W) chỉ đỡ 11% (ngủ vi mô) đến 30% (ngủ nhẹ).

## Chỉnh tham số (hạt giống phát triển 1–20, C1, triển khai A = mọi trạm VNPT có NR700, s = 0,10, ngủ vi mô)

`runs_tune.csv`. Không cấu hình λ_h × λ_f nào giảm được số người mất kênh cứu hộ quá 24 giờ so với v3 (5.007 người); mọi cấu hình đều ngang hoặc tệ hơn (5.010–7.142). Bật NR700 ở mọi trạm còn ắc quy cho 10.217 người, gấp đôi v3. Vì vậy chốt λ_h = λ_f = 0 (`frozen.json`), tức v4 về lại v3.

## Thăm dò ngoài kế hoạch (hạt giống phát triển 1–10, C1)

`e5_probe_s_sleep.py`, mức ngủ {vi mô, nhẹ} × triển khai {A, B} × s ∈ {0,10; 0,35; 0,50}.

Người mất kênh cứu hộ quá 24 giờ: v3 là 5.644–5.702; v4 (λ_h = 0) là 5.572–5.856; v4 (λ_h = 1) là 5.891–8.461. Không có vùng tham số nào cho thấy lợi ích rõ.

## Đối chiếu dự đoán

| Dự đoán | Kết quả |
|---|---|
| P1 | sai |
| P4 (NR luôn bật thua) | đúng |
| P5 | sai |
| P2, P3 | đúng một cách tầm thường, vì v4 chốt = v3 |
| P6 | không kiểm được: λ_f không cải thiện giờ có sóng tại cơ sở y tế (6,3–6,8 giờ ở mọi λ_f) |

Không chạy hạt giống giữ riêng, vì cấu hình chốt trùng v3.

## Vì sao

Thôn mất kênh quá 24 giờ dưới v3 không phải vì thiếu năng lượng vô tuyến. Nguyên nhân là chuỗi viba đứt, trạm chết, hoặc ắc quy cạn trước khi điện về. Một sóng mang rẻ hơn 11–30% mà chỉ phục vụ máy 5G không chạm tới chỗ nghẽn đó.

## Phát hiện phụ đáng dùng

Cơ sở y tế có ít giờ có sóng nhất chỉ có khoảng 6–7 giờ trong 72 giờ (trung bình 20 hạt giống, C1), dưới mọi chính sách. Đây là giới hạn cấu trúc, không phải giới hạn lịch: cần phương án dự phòng vật lý như vệ tinh, máy phát hoặc ắc quy lớn hơn.
