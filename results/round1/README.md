# Kết quả vòng 1: bản sao số Bảo Yên, kịch bản mất điện kiểu Yagi

> **Lưu ý 09/12/2026.** Mô hình ở đây chưa có truyền dẫn viba. Khi thêm cây viba (kiểm thử áp lực, `results/stress/README.md`), lịch v1 bên dưới **thua** luân phiên bằng tay (−10,2% dân-giờ); bản v3 biết cây viba và có chế độ chỉ giữ viba thắng ở 9/9 tình huống. Hồ sơ và video dùng kết quả kiểm thử áp lực làm kết quả chính.


- **Mã nguồn tạo ra các số dưới đây:** commit `0e1e733`. Chạy lại:
  - `cd sim && uv run songsong run --config configs/baoyen_yagi.yaml --out ../results/round1`, khoảng 20 s cho 50 seed × 7 chính sách trên MacBook;
  - `cd sim && uv run python scripts/sensitivity.py 50` → `sensitivity.md`.
- **Vùng:** bbox 104,25–104,65°E, 22,10–22,45°N; 168.095 dân (WorldPop 2020), 1.016 ô 100 m có dân.
- **Trạm: 130 trạm TỔNG HỢP** (Viettel 60, VNPT 40, MobiFone 30; 21 trạm có 5G). OpenCelliD không có cell nào trong vùng.
- **Kịch bản:** 72 giờ, bước 15 phút, 50 kịch bản ngẫu nhiên. Điện lưới về sau 24–96 giờ; 30% trạm có máy phát sau 12–60 giờ.
- **Mô hình điện:**
  - "chỉ giữ vùng phủ" = giữ sóng mang 4G băng thấp trên cả 3 sector, tắt các lớp dung lượng (4G băng cao, 5G);
  - đầy đủ = mọi sóng mang 4G + 5G.
- **Ràng buộc áp cho MỌI chính sách:** trạm đã bật giữ ít nhất 1 giờ.

## Bảng chính (trung bình 50 seed)

| Chính sách | % dân-giờ có liên lạc | so với B2 | người tối liên tục > 24 h | cụm dân cư tối > 24 h | giờ có sóng, người ở phân vị 5% | bật/tắt tối đa mỗi trạm |
|---|---|---|---|---|---|---|
| B0 mỗi trạm tự chạy tới cạn | 70,7 | −14,0% | 41.115 | 24,3 | 27,7 | 3 |
| B1 chỉ giữ vùng phủ, tĩnh | 74,1 | −9,9% | 34.209 | 21,7 | 29,8 | 3 |
| B2-site luân phiên bật/tắt nguyên trạm | 75,5 | −8,2% | 24.252 | 16,3 | 28,4 | 3 |
| B2 luân phiên, chỉ giữ vùng phủ | 82,3 | 0 | 21.012 | 14,4 | 31,0 | 5 |
| TelcoAlive v0 (tham lam) | 79,1 | −3,9% | 28.792 | 19,6 | 30,6 | 15 |
| **TelcoAlive v1** (nhịp năng lượng toàn vùng + ưu tiên nơi tối lâu) | **84,8** | **+3,1%** | 10.059 | 7,2 | **31,9** | 15 |
| **TelcoAlive v2** (nhịp theo từng trạm + ưu tiên nơi tối lâu) | 79,5 | −3,4% | **816** | **0,4** | 31,2 | 15 |

CI 95% dân-giờ (bootstrap theo từng chính sách, chưa ghép cặp): B2 9,12–9,24 triệu; v1 9,42–9,52 triệu; v2 8,83–8,92 triệu.

## Độ nhạy (8 trường hợp, `sensitivity.md`)

- **v1 so với B2:**
  - dân-giờ **cao hơn ở 8/8** trường hợp (+1,8% đến +7,0%);
  - người tối > 24 h **thấp hơn ở 7/8**; ngoại lệ là ắc quy 19,2 kWh: 13.557 so với 7.490.
- **v2 so với B2:**
  - người tối > 24 h **thấp nhất ở 8/8** (0 đến 20.086, so với 7.490 đến 24.695 của B2);
  - đổi lại dân-giờ thấp hơn 1,0% đến 3,4%.
- **Tắt lớp dung lượng (B2 so với B2-site):** +5,0% đến +9,3% dân-giờ. Khi **mọi trạm đều có 5G**, mức này là **+18,0%**, so với +8,9% khi 21/130 trạm có 5G. Phần đóng góp riêng của 5G tăng theo độ phủ 5G.

## Đọc kết quả một cách trung thực

1. **Phối hợp luân phiên có giá trị lớn.** Không phối hợp (B0) giữ 70,7% dân-giờ; luân phiên bằng tay giữ 82,3%.
2. **Tắt lớp dung lượng là đòn bẩy rõ** (+8,9%). Phần do 5G nhân đôi khi mọi trạm có 5G (+18,0%), vì một trạm 5G tiêu thụ 2,5–3,5 lần trạm 4G. Ở vùng núi hiện ít trạm 5G, nên phần lớn lợi ích hôm nay đến từ 4G băng cao. Phần 5G sẽ lớn dần khi 5G phủ rộng.
3. **Thuật toán tham lam (v0) thua luân phiên bằng tay.** Nó tối ưu từng thời điểm và đốt ắc quy sớm. Đây là lý do có v1 và v2. Thiết kế của hai phiên bản này được ghi trước khi chạy và không dò tham số.
4. **Có một đường đánh đổi ổn định:**
   - v1 cho nhiều dân-giờ nhất và giảm khoảng một nửa số người bị cô lập so với luân phiên bằng tay;
   - v2 cho ít người bị cô lập nhất, đổi lại khoảng 3% dân-giờ.
   - Người điều hành chọn mục tiêu.
5. **Đã sửa sau review độc lập** (commit `0e1e733`). Bản trước tính điện chế độ "chỉ giữ vùng phủ" như 1 sector trong khi vùng phủ là 3 sector. Lỗi này thổi phồng con số "điều khiển lớp 5G +7,5%" và cho v2 "0 người cô lập" nhờ bật tắt không giới hạn (tới 88 lần trong 72 giờ). Các số cũ không còn dùng.

## Giới hạn

- Vị trí trạm, lớp 5G và trạm kiên cố là tổng hợp, chỉ một bố trí (seed 0). CI chỉ phản ánh độ ngẫu nhiên của kịch bản.
- Công suất, ắc quy và link budget là giả định có nguồn hoặc ghi rõ trong `sim/configs/power.yaml`.
- Trạm có điện không nạp lại ắc quy trong 72 giờ; chỉ xét có hay không có sóng, chưa xét dung lượng.
- Máy phát đến ngẫu nhiên, chưa tối ưu hậu cần.
- Chi phí năng lượng của mỗi lần bật trạm chưa mô hình hóa, chỉ có ràng buộc giữ ít nhất 1 giờ.
