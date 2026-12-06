| file | source | fetched | sha256 |
|---|---|---|---|
| Copernicus_DSM_COG_10_N22_00_E104_00_DEM.tif | https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N22_00_E104_00_DEM/Copernicus_DSM_COG_10_N22_00_E104_00_DEM.tif | 2026-12-07 | 9279fc6536d78d0a2a5bcda832c2ce65d315633f62556a12d6c21d793035a3a4 |
| vnm_ppp_2020_constrained.tif | https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/2020/BSGM/VNM/vnm_ppp_2020_constrained.tif | 2026-12-07 | ce1e774cdbfd03a63548afb7228b5d2b03d8b976ea9ac5fdd62617be5d6dcf6f |

## Kiểm tra nhanh (07/12/2026, bbox baoyen)
- DEM Copernicus GLO-30: 46,5–1.262,9 m (thung lũng sông Hồng thấp hơn mốc 50 m kế hoạch dự kiến; hợp lý).
- WorldPop 2020 constrained: tổng 168.095 người trong bbox, 1.016 ô 100 m có dân (bản constrained chỉ gán dân vào ô có nhà).
- Thôn OSM: CHƯA tải được (overpass-api.de quá tải 502; hai mirror lỗi CSDL phía họ). Dự phòng: cụm dân cư từ WorldPop (Task 4).

## Trạm (07/12/2026): DỮ LIỆU TỔNG HỢP
- Chưa có token OpenCelliD → `songsong sites --synthetic --seed 0`: Viettel 60, VNPT 40, MobiFone 30 trạm, đặt gần ô có dân (xác suất ~ căn bậc hai dân số, lệch ~1 km).
- Căn cứ số trạm: Lào Cai 395/1.221 BTS hỏng trong Yagi (báo Lào Cai) → ~0,19 trạm/km² toàn tỉnh; vùng núi thưa hơn → ~130 trạm cho bbox ~1.600 km². Giả định.
- Lớp 5G tổng hợp: Viettel 30%, VNPT 15%, MobiFone 10% số trạm. Giả định.
- Trạm kiên cố cấp 4: trạm gần nhất với tâm mỗi cụm dân cư 2,5 km (27 cụm, xấp xỉ cấp xã, theo Thông tư 14/2025 Đ11.2.b).
- OpenCelliD (CC BY-SA 4.0) sẽ thay thế khi có token.
