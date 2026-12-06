# Kết quả vòng 1: bản sao số Bảo Yên, kịch bản mất điện kiểu Yagi

- Lệnh: `cd sim && uv run songsong run --config configs/baoyen_yagi.yaml --out ../results/round1`
- Độ nhạy: `cd sim && uv run python scripts/sensitivity.py 50` → `sensitivity.md`
- Commit mã: 8c7ed6f (+ commit chứa thư mục này). Thời gian chạy 50 seed, 7 chính sách: 40,8 s trên MacBook.
- Vùng: bbox 104,25–104,65°E, 22,10–22,45°N; 168.095 dân (WorldPop 2020), 1.016 ô có dân.
- **Trạm: 130 trạm TỔNG HỢP** (Viettel 60, VNPT 40, MobiFone 30). OpenCelliD không có cell nào trong vùng.
- Chân trời 72 giờ, bước 15 phút, 50 kịch bản ngẫu nhiên (điện lưới về sau 24–96 giờ; 30% trạm có máy phát sau 12–60 giờ).

## Bảng chính (trung bình 50 seed)

| Chính sách | % dân-giờ có liên lạc | so với B2 | người tối liên tục > 24 h | cụm dân cư tối > 24 h |
|---|---|---|---|---|
| B0 mỗi trạm tự chạy tới cạn | 74,0 | −15,9% | 34.342 | 21,8 |
| B1 tắt 5G tĩnh | 81,4 | −7,6% | 24.292 | 17,0 |
| B2-site luân phiên bật/tắt nguyên trạm | 81,9 | −7,0% | 21.289 | 14,9 |
| B2 luân phiên, tắt lớp 5G | 88,1 | 0 | **8.191** | **6,3** |
| Sóng Sống v0 (tham lam) | 90,8 | +3,1% | 18.067 | 13,9 |
| Sóng Sống v1 (nhịp năng lượng toàn vùng + ưu tiên nơi tối lâu) | **91,3** | **+3,6%** | 8.143 | 6,0 |
| Sóng Sống v2 (nhịp theo từng trạm + ưu tiên nơi tối lâu) | 86,8 | −1,4% | **0** | **0** |

CI 95% dân-giờ: B2 9,79–9,87 triệu; v0 10,09–10,18; v1 10,14–10,22; v2 9,66–9,72 triệu.
Thời gian trung vị để quay lại 90% dân có sóng: B2 30,9 h; v1 7,0 h; v2 27,8 h.

## Đọc kết quả một cách trung thực

1. **Phối hợp luân phiên có giá trị lớn.** B0 (thực tế khi không phối hợp) chỉ giữ được 74% dân-giờ; luân phiên giữ được 88%.
2. **Điều khiển theo lớp 5G có giá trị rõ.** Luân phiên chỉ tắt lớp 5G (B2) hơn bật tắt nguyên trạm (B2-site) 7,5% dân-giờ, và giảm người mất liên lạc quá 24 giờ từ 21.289 xuống 8.191. Kết luận giữ nguyên ở mọi trường hợp độ nhạy (+2,7% đến +11,3%).
3. **Sóng Sống v0 hơn B2 về dân-giờ nhưng thua rõ về người mất liên lạc kéo dài** (18.067 so với 8.191). Nguyên nhân: thuật toán tham lam tối ưu từng thời điểm, đốt ắc quy sớm, rồi bỏ tối nhiều nơi về sau. B2 bật một nhà mạng mỗi lúc nên tự trải năng lượng theo thời gian. Kết luận này giữ nguyên ở mọi trường hợp độ nhạy. **v0 chưa đạt mục tiêu của thiết kế**, vì thiết kế đặt cả hai chỉ số làm chỉ số chính.
4. Giả thuyết ghi trước khi chạy: thêm (a) nhịp tiêu năng lượng theo thời gian điện dự kiến trở lại (60 h, trung bình giả định kịch bản, không dò) và (b) ưu tiên nơi đã tối lâu nhất, thì giữ được lợi thế dân-giờ mà không làm tăng người mất liên lạc kéo dài.
   - **v1** (nhịp trên tổng năng lượng cả vùng) xác nhận giả thuyết ở kịch bản gốc: +3,6% dân-giờ, tối >24 h ngang B2. Nhưng độ nhạy cho thấy khi năng lượng dư (ắc quy 19,2 kWh, Hata mở), v1 vẫn để trạm duy nhất phủ một thôn chạy liên tục tới cạn, nên thôn đó tối một mạch dài.
   - **v2** (nhịp theo từng trạm, ghi thiết kế trước khi chạy; vòng lặp cuối cùng theo quyết định ghi trong sổ): **0 người tối liên tục >24 h ở cả 7 trường hợp độ nhạy**, đổi lại −0,5% đến −2,9% dân-giờ (+2,2% khi ắc quy 19,2 kWh).
5. **Kết luận vòng 1:** có một đường đánh đổi ổn định giữa *tổng dân-giờ* (v1) và *không ai bị cô lập quá 24 giờ* (v2). Luân phiên bằng tay (B2) nằm dưới cả hai ở chỉ số mà mỗi bên ưu tiên. v2 đạt điều đó bằng cách cho mỗi thôn những **khung giờ có sóng** thay vì sóng liên tục rồi tắt hẳn, nên bảng điều hành cho xã (K4) phải công bố lịch có sóng.
6. Đã thử ba phiên bản và công bố cả ba. Không phiên bản nào được dò tham số theo kết quả.

## Giới hạn

- Vị trí trạm, lớp 5G và trạm kiên cố là tổng hợp. Công suất trạm, ắc quy và link budget là giả định, có nguồn hoặc ghi rõ trong `sim/configs/power.yaml`.
- Trạm có điện không nạp lại ắc quy trong 72 giờ; không có nhu cầu dung lượng (chỉ xét có hay không có sóng); máy phát đến ngẫu nhiên, chưa tối ưu hậu cần.
