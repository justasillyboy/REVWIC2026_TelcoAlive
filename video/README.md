# Video vòng 1 (2–3 phút): TelcoAlive, bản 4 (22/12/2026)

Kết quả: `video/TelcoAlive_REVWIC2026_vong1_v4.mp4` (1920×1080, 24 fps, 179,71 giây; không đưa vào git), khung hình ở `build/final_v4/`. Bản 3 (13/12) giữ nguyên ở `video/TelcoAlive_REVWIC2026_vong1_v3.mp4` và `build/final_v3/`. Bản 2 (09/12) vẫn ở `video/TelcoAlive_REVWIC2026_vong1_v2.mp4`, khung hình ở `build/final_v2/`; bản 1 ở `build/TelcoAlive_v1_old.mp4`.

**Bản 4 khác bản 3** (không render lại Blender):
- **r2:** lời mới, có kết quả "khi đứt viba, số người bị cô lập quá một ngày giảm 60%". Khi lời đọc tới đó, biểu đồ cột mờ đi và hiện "-60%", 46.013 xuống 18.573 người (`results/stress/README.md`, C1, B2 so với v3). Lời dự kiến dài 10,63 giây nên đã rút còn 9,70 giây: bỏ "giữ riêng" (vẫn ghi trên hình), "hơn làm tay ở từng kịch bản" thành "đều hơn làm tay".
- **title, w1:** chữ theo tên đề tài đã chốt ("vùng núi", "thiên tai làm mất điện").
- **p2:** nhãn ghi rõ đây là mô hình, 6 giờ mỗi mạng là giả định của đội (chính sách B2).
- **k2:** bỏ dòng dân-giờ cộng dồn so với làm tay (số của một kịch bản, bị cắt ở mép phải).
- **k2b:** bỏ cảnh cột sóng (chữ "5G" bị ngược), cả đoạn là biểu đồ công suất; cột đầu hiện sớm hơn để khớp lời.
- **k3, k4, k5:** nhãn và huy hiệu ở dải trên (0-132 px), phụ đề ở dải dưới (912-1080 px), dashboard chỉ nằm ở giữa. Thẻ "+8.155 người" che trọn hai thẻ dưới. k4 chuyển sang màn hình xã sớm hơn, khớp lời. k5 không hiện hàng chỉ số phía trên, vì đó là số phát lại của một kịch bản, không phải kết quả K5.
- **Phụ đề k1, k2, k2b, k3:** đổi câu theo mốc đo trong file giọng (`SUB_AT` trong `compose_v2.py`); bản 3 đổi sớm tới 1,3 giây.

**Đã kiểm ở bản 4 (22/12):** thời lượng 179,71 giây (4.313 khung); âm lượng -15,6 LUFS, đỉnh -0,5 dBFS; các đoạn câm trùng bản 3 (2,3 giây ở thẻ tiêu đề, dưới 1,1 giây quanh đoạn VTV, 1,4 giây cuối); không có đoạn đen; khung hình mẫu ở mọi đoạn đã sửa và các chỗ nối quanh chúng; c1, p1, c4, w2, s1, s2, e1, credits giống bản 3 từng byte; số 46.013, 18.573 và 50/50 tính lại từ `runs_stress_holdout.csv`.
**Chưa kiểm được:** chưa có người nghe lại: phát âm và ngữ điệu câu r2 mới, độ cân giữa nhạc và lời. Cần nghe một lượt trước khi nộp.

**Bản 3 khác bản 2:** thêm đoạn k5 (chức năng 5, kế hoạch dự phòng trước mùa bão, thẻ "Dự phòng" của dashboard, số từ `results/k5/README.md`, seed 101–150); w2 thành năm chức năng cho khớp WIC-02 v4; r1 gộp vào r2; lời k3, k4 gọn lại để tổng thời lượng vẫn dưới 3 phút. Không cảnh 3D nào đổi, nên không phải render lại Blender.

## Cấu trúc
Một nguồn duy nhất cho dòng thời gian: `video/tools/timeline.py`. Lời bình và cách đọc thuật ngữ nằm trong `video/tools/narration.py` (bảng `PRON`).

| Đoạn | Nội dung | Hình |
|---|---|---|
| title | Tiêu đề | HTML `video/motion` |
| c1, p1, c4 | Bão Yagi: 6.200 trạm mất điện; "trạm không hỏng mà cạn điện"; Cục trưởng cho phép roaming | VTV1 8/9/2024, VTV24 16/9/2024 (ghi nguồn trên hình) |
| p2 | Luân phiên bằng tay, câu hỏi "bật trạm nào…" | 3D A: B2, có viba, seed 26 |
| w1, w2 | TelcoAlive là gì, 4 chức năng | HTML |
| s1, s2 | Bản sao số Bảo Yên; mất điện | 3D B, C |
| k1 | Bản đồ phụ thuộc, chuỗi viba | 3D D |
| k2 | Lập lịch mỗi 15 phút | 3D E: v3, giờ 2–30 |
| k2b | 5G tốn 2,5–3,5 lần; chỉ giữ 4G băng thấp; chỉ giữ viba ở trạm trung chuyển | HTML cả đoạn |
| k3, k4 | Lớp dữ liệu trạm; bảng điều hành | Dashboard web `dashboard/`, quay từng khung, có zoom |
| k5 | Dự phòng trước mùa bão: 10 đầu cuối vệ tinh giảm 68% số người mất kênh cứu hộ quá 24 giờ khi đứt viba; 10 bộ ắc quy thêm dưới 10% | Dashboard, thẻ "Dự phòng" (`?view=backup`); máy quay: bản đồ rồi bảng so sánh (cả hai tình huống, kể cả tình huống "thôn đông dân nhất" thắng) |
| r2 | 9 tình huống × 50 kịch bản giữ riêng; thắng ở từng kịch bản; khi đứt viba, số người bị cô lập quá 24 giờ giảm 60% | HTML, số từ `results/stress/README.md` (seed 101–150). Cảnh r1, r3 vẫn còn trong `motion/index.html` nhưng không dùng |
| e1 | Vòng tới, khẩu hiệu | 3D H, bình minh |
| credits | Nguồn, nhạc CC BY | HTML |

## Dựng lại
```bash
cd sim && .venv/bin/python ../video/tools/export_scene_data.py && .venv/bin/python ../video/tools/bake_terrain_tex.py
cd sim && .venv/bin/python ../dashboard/export_data.py                       # dữ liệu dashboard
<venv có edge-tts> video/tools/make_vo.py                                     # giọng vi-VN-NamMinhNeural +10%; chạy lại nếu dịch vụ từ chối
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P video/tools/blender_scene_v2.py   # khoảng 40 phút, M1 Pro
<venv có playwright> video/tools/capture_motion.py                            # HTML + dashboard (dùng Chrome có sẵn)
sim/.venv/bin/python video/tools/compose_v2.py                                # phụ đề, nhãn, âm thanh, MP4 (VER trong file: v4)
```
- Nhạc: "Five Armies", Kevin MacLeod (incompetech.com), CC BY 4.0. Xem `assets/music/LICENSE.txt`.
- Tiếng VTV (c1, c4) được tách lại từ video bản 1, vì thư mục clip gốc đã bị dọn. Khung hình VTV lấy từ `build/vtv/`.
- `capture_motion.py` chỉ phục vụ hai thư mục `dashboard/` và `video/motion/`, trên 127.0.0.1.
