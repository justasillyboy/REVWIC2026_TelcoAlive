# Video vòng 1 (2–3 phút): TelcoAlive, bản 2 (09/12/2026)

Kết quả: `video/TelcoAlive_REVWIC2026_vong1_v2.mp4` (1920×1080, 24 fps, khoảng 179 giây; không đưa vào git). Bản 1 cũ nằm ở `build/TelcoAlive_v1_old.mp4`.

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
| k2b | 5G tốn 2,5–3,5 lần; chỉ giữ 4G băng thấp; chỉ giữ viba ở trạm trung chuyển | HTML |
| k3, k4 | Lớp dữ liệu trạm; bảng điều hành | Dashboard web `dashboard/`, quay từng khung, có zoom |
| r1–r3 | 9 tình huống; thắng 9/9; kết quả âm cũng công bố | HTML, số từ `results/stress/README.md` (seed 101–150) |
| e1 | Vòng tới, khẩu hiệu | 3D H, bình minh |
| credits | Nguồn, nhạc CC BY | HTML |

## Dựng lại
```bash
cd sim && .venv/bin/python ../video/tools/export_scene_data.py && .venv/bin/python ../video/tools/bake_terrain_tex.py
cd sim && .venv/bin/python ../dashboard/export_data.py                       # dữ liệu dashboard
<venv có edge-tts> video/tools/make_vo.py                                     # giọng vi-VN-NamMinhNeural +10%; chạy lại nếu dịch vụ từ chối
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P video/tools/blender_scene_v2.py   # khoảng 40 phút, M1 Pro
<venv có playwright> video/tools/capture_motion.py                            # HTML + dashboard (dùng Chrome có sẵn)
sim/.venv/bin/python video/tools/compose_v2.py                                # phụ đề, nhãn, âm thanh, MP4
```
- Nhạc: "Five Armies", Kevin MacLeod (incompetech.com), CC BY 4.0. Xem `assets/music/LICENSE.txt`.
- Tiếng VTV (c1, c4) được tách lại từ video bản 1, vì thư mục clip gốc đã bị dọn. Khung hình VTV lấy từ `build/vtv/`.
- `capture_motion.py` chỉ phục vụ hai thư mục `dashboard/` và `video/motion/`, trên 127.0.0.1.
