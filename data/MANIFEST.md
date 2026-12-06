| file | source | fetched | sha256 |
|---|---|---|---|
| Copernicus_DSM_COG_10_N22_00_E104_00_DEM.tif | https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N22_00_E104_00_DEM/Copernicus_DSM_COG_10_N22_00_E104_00_DEM.tif | 2026-12-07 | 9279fc6536d78d0a2a5bcda832c2ce65d315633f62556a12d6c21d793035a3a4 |
| vnm_ppp_2020_constrained.tif | https://data.worldpop.org/GIS/Population/Global_2000_2020_Constrained/2020/BSGM/VNM/vnm_ppp_2020_constrained.tif | 2026-12-07 | ce1e774cdbfd03a63548afb7228b5d2b03d8b976ea9ac5fdd62617be5d6dcf6f |

## Kiểm tra nhanh (07/12/2026, bbox baoyen)
- DEM Copernicus GLO-30: 46,5–1.262,9 m (thung lũng sông Hồng thấp hơn mốc 50 m kế hoạch dự kiến; hợp lý).
- WorldPop 2020 constrained: tổng 168.095 người trong bbox, 1.016 ô 100 m có dân (bản constrained chỉ gán dân vào ô có nhà).
- Thôn OSM: CHƯA tải được (overpass-api.de quá tải 502; hai mirror lỗi CSDL phía họ). Dự phòng: cụm dân cư từ WorldPop (Task 4).
