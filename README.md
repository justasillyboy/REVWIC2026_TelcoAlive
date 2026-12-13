# TelcoAlive: giữ liên lạc vùng núi khi thiên tai làm mất điện trạm

Đội TelcoAlive (HCMUTE), dự thi **REV WIC 2026**, chủ đề "Đổi mới sáng tạo trong ứng dụng công nghệ 5G".

Bão Yagi (9/2024) làm 6.285 trạm thu phát sóng ngừng hoạt động, phần lớn vì **mất điện lưới**, không phải vì hỏng. Khi đó các nhà mạng phát sóng luân phiên theo thỏa thuận làm bằng tay. Chưa có công cụ nào trả lời câu hỏi: *bật trạm nào, của nhà mạng nào, vào lúc nào để nhiều người nhất còn gọi được cứu hộ?*

TelcoAlive là bộ điều phối trung lập cho cả ba nhà mạng. Nó chỉ đề xuất; kỹ sư nhà mạng duyệt từng lệnh.

| | Chức năng | Mã |
|---|---|---|
| K1 | Bản đồ phụ thuộc: vùng phủ theo địa hình và dân số, thôn nào chỉ còn một trạm, trạm nào là mắt xích của chuỗi viba | `sim/src/songsong/` |
| K2 | Bộ lập lịch liên nhà mạng, 15 phút một lần: chọn trạm phát; tắt 5G và 4G băng cao, giữ một sóng 4G băng thấp; ở trạm trung chuyển tắt vô tuyến, giữ viba; roaming khẩn cấp | `sim/src/songsong/` |
| K3 | Lớp dữ liệu trạm: ắc quy, điện lưới, máy phát; chọn trạm cần gắn bộ đo | `sim/scripts/k3_*.py` |
| K4 | Bảng điều hành web cho kỹ sư và ban chỉ huy xã | `dashboard/` |
| K5 | Kế hoạch dự phòng trước mùa bão: đặt đầu cuối vệ tinh ở đâu | `sim/scripts/k5_*.py` |

## Kết quả chính (mô phỏng)

Bản sao số huyện Bảo Yên cũ (Lào Cai): 168.095 dân (WorldPop 2020), địa hình Copernicus DEM 30 m, **130 trạm tổng hợp** của 3 nhà mạng nối bằng cây viba, mất điện kiểu Yagi trong 72 giờ. Thuật toán chốt trên 50 kịch bản phát triển (seed 1–50), rồi chạy **một lần** trên 50 kịch bản giữ riêng (seed 101–150). Dự đoán được ghi trong mã nguồn trước khi chạy.

| Kết quả trên kịch bản giữ riêng | Số | Chi tiết |
|---|---|---|
| Dân-giờ có liên lạc so với luân phiên thủ công, 9 tình huống thiên tai vùng núi | hơn ở **9/9 tình huống, 50/50 kịch bản mỗi tình huống**; +10,4% đến +21,7% khi có chuỗi viba | [results/stress](results/stress/README.md) |
| Người bị cô lập quá 24 giờ, tình huống chuỗi viba (C1) | **46.013 → 18.573** (−60%) | [results/stress](results/stress/README.md) |
| 10 đầu cuối vệ tinh đặt theo K5 | giảm **68%** (C1) và **51%** (mọi rủi ro cùng lúc) số người mất kênh cứu hộ quá 24 giờ | [results/k5](results/k5/README.md) |
| 10 bộ ắc quy thêm | giảm tối đa 9%: 42–46% số giờ mất kênh do đứt chuỗi viba, ắc quy không sửa được | [results/k5](results/k5/README.md) |
| Thiếu dữ liệu ắc quy thật | thêm 8.155 người bị cô lập; 40 bộ đo đặt theo K1 đạt mức như biết toàn bộ | [results/k3_telemetry](results/k3_telemetry/README.md) |

**Kết quả không có lợi cũng được giữ lại:**

- Đặt vệ tinh theo dân số đạt 56% khi mọi rủi ro cùng lúc, hơn K5 (51%), nhưng chỉ đạt 5% ở C1.
- Lịch vòng 1 (v1) thua luân phiên thủ công khi thêm cây viba (−10,2%). Đó là lý do có v3.
- Lớp cứu hộ 5G NR700 (E5) không giảm số người mất kênh cứu hộ, xem [results/e5](results/e5/README.md).

**Giới hạn:** vị trí trạm, công suất và dung lượng ắc quy là dữ liệu tổng hợp hoặc giả định, vì OpenCelliD không có cell nào trong vùng. Mọi số trên là mô phỏng, chưa đo trên mạng thật.

## Chạy lại

Cần [uv](https://docs.astral.sh/uv/) và khoảng 75 MB dữ liệu mở. Đã thử từ một bản clone sạch ngày 13/12/2026 trên MacBook (Apple Silicon): `runs_stress_holdout.csv` trùng từng byte với bản trong repo.

```bash
git clone https://github.com/justasillyboy/REVWIC2026_TelcoAlive.git && cd REVWIC2026_TelcoAlive/sim
uv sync
uv run pytest -q                                                      # 112 kiểm thử
uv run songsong fetch --config configs/baoyen_yagi.yaml               # DEM + WorldPop, sha256 trong data/MANIFEST.md
uv run songsong sites --config configs/baoyen_yagi.yaml --synthetic --seed 0   # 130 trạm tổng hợp
uv run python scripts/stress_mountain.py holdout ../out_stress        # 9 tình huống x 50 kịch bản giữ riêng, khoảng 4 phút
cmp ../out_stress/runs_stress_holdout.csv ../results/stress/runs_stress_holdout.csv && echo "trùng khớp"
```

Lệnh cho từng kết quả khác nằm trong README của thư mục `results/` tương ứng.

**Bảng điều hành:** `cd dashboard && python3 -m http.server 8000`, rồi mở `http://localhost:8000`. Thẻ "Dự phòng" ở `?view=backup`. Dữ liệu là một kịch bản mô phỏng (seed 26, C1), xuất bằng `dashboard/export_data.py`.

## Cấu trúc

```text
sim/        mô phỏng: vùng phủ, mô hình điện, chính sách, Monte Carlo (Python, uv)
results/    bảng, hình và README cho từng thí nghiệm: round1, stress, k3_*, k5, e5
dashboard/  bảng điều hành web (HTML/JS, không cần cài đặt)
edge/       đo điện năng Raspberry Pi 5 + Hailo-8L (cho vòng sau)
video/      công cụ dựng video giới thiệu
dossier/    công cụ dựng hồ sơ WIC-02 từ mẫu chính thức
docs/       văn bản chính thức của cuộc thi, thiết kế, kế hoạch
data/       MANIFEST.md (nguồn, ngày tải, sha256); dữ liệu tải về không đưa vào git
```

## Dữ liệu, giấy phép và việc dùng AI

- Dữ liệu: WorldPop 2020 (CC BY 4.0), Copernicus DEM GLO-30, OpenCelliD (CC BY-SA 4.0), OpenStreetMap (ODbL), 3GPP TR 38.864. Không dùng dữ liệu cá nhân hay dữ liệu vận hành của nhà mạng.
- Không phát sóng vô tuyến. Thử nghiệm 5G ở vòng sau chạy hoàn toàn bằng phần mềm qua ZeroMQ.
- Đội dùng trợ lý AI (Claude) để tra cứu, lập trình và soạn thảo. Đội đã kiểm tra, chạy lại và giải thích được toàn bộ kết quả.
- `docs/official/` là văn bản do Ban Tổ chức REV WIC công bố, giữ để đối chiếu.
