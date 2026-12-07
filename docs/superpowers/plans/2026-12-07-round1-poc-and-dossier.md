# Sóng Sống: PoC và hồ sơ vòng 1 (đến 31/12/2026)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Có hồ sơ vòng 1 nộp trước 29/12/2026, gồm:
- bản thuyết minh 5 trang (mẫu WIC-02) và đơn đăng ký (mẫu WIC-01);
- video 2–3 phút;
- một PoC tái lập được: bản sao số khu vực huyện Bảo Yên cũ (Lào Cai) trong kịch bản mất điện kiểu Yagi, so "luân phiên bằng tay" với lịch luân phiên do Sóng Sống tính, bằng **dân-giờ còn liên lạc**;
- số đo điện năng mỗi lần suy luận trên Pi 5 + Hailo-8L.

**Architecture:**
- Gói Python `songsong` chạy trên Mac.
  - Dữ liệu mở (DEM, dân số, trạm, thôn) → ma trận phủ sóng trạm × ô lưới 100 m → bộ mô phỏng bước 15 phút.
  - Các chính sách (B0, B1, B2, Sóng Sống v0) quyết định chế độ từng trạm theo thời gian. Bộ chỉ số tính dân-giờ, người mất liên lạc quá 24 giờ.
- Một script đo điện năng riêng chạy trên Pi 5.
- Hồ sơ viết bằng tiếng Việt từ kết quả chạy thật.

**Tech Stack:** Python 3.12, uv, numpy, pandas, rasterio, pyproj, shapely, geopandas, networkx, matplotlib, pyyaml, pytest. Pi 5: Raspberry Pi OS 64-bit, `hailo-all` (HailoRT cho dòng Hailo-8), `vcgencmd`.

**Spec:** `REVWIC2026/docs/2026-12-07-song-song-design.md` (bản 2). Research: `REVWIC2026/docs/research-2026-12-07.md`. Thể lệ: `REVWIC2026/docs/official/`.

## Global Constraints

- Hạn nộp hồ sơ vòng 1: hết ngày 31/12/2026 trên www.revwic.vn. **Mục tiêu nội bộ: nộp trước 29/12.**
- Thuyết minh **tối đa 05 trang, kể cả trang bìa**, theo đúng mẫu `202612-5ea85681-wic-02-de-xuat-y-tuong-vong-1-ten-doi.docx`, đủ 9 mục của mẫu. Phải ghi rõ loại dữ liệu (công khai, tổng hợp, mẫu) và khai báo mức độ dùng AI.
- Video 02–03 phút (khuyến khích, không bắt buộc).
- **Không phát sóng vô tuyến.** Mọi thứ chạy trên mô phỏng hoặc phần cứng không phát.
- Đơn vị cố định trong code:
  - thời gian tính bằng giờ (`_h`);
  - công suất W, năng lượng Wh;
  - tọa độ vào ở EPSG:4326, tính khoảng cách ở EPSG:32648 (UTM 48N).
- Mọi ngẫu nhiên đi qua `numpy.random.Generator` có seed. Một lệnh phải chạy lại được toàn bộ bảng kết quả.
- Không commit dữ liệu thô lớn hay khóa API. Token OpenCelliD chỉ nằm trong biến môi trường `OPENCELLID_TOKEN`. `data/raw/` nằm trong `.gitignore`.
- Ghi nguồn OpenCelliD (CC BY-SA 4.0) ở mọi hình hoặc bảng dùng dữ liệu đó.
- Mọi số liệu đưa vào hồ sơ phải có nguồn trong `docs/research-2026-12-07.md` hoặc là kết quả chạy từ repo. Giả định ghi rõ là giả định.
- Phần cứng biên: **Raspberry Pi 5 + Hailo-8L**; Jetson AGX Orin chỉ làm tham chiếu. Giữ nguyên thẻ nhớ đang chạy stack Hailo-10H của dự án UAV; Hailo-8L chạy trên thẻ nhớ riêng.

## Review Focus

1. **Ô không có ai phủ ngay cả lúc bình thường** không được tính là "mất liên lạc do chính sách". Chỉ số chỉ tính trên các ô được phủ ở trạng thái lưới điện bình thường. Test nằm ở Task 6.
2. **Ắc quy cạn giữa bước thời gian:** SoC không bao giờ âm; trạm tối từ bước mà SoC chạm mức sàn. Test nằm ở Task 5.
3. **Trạm có điện lưới hoặc máy phát** luôn chạy chế độ FULL bất kể chính sách. Bộ mô phỏng ghi đè quyết định, nên chính sách luân phiên không thể tắt nhầm trạm có điện. Test nằm ở Task 6.
4. **Nhà mạng không có trạm nào trong vùng** bị bỏ qua lượt trong luân phiên bằng tay, không tạo ra một khối giờ tối. Test nằm ở Task 7.
5. **OpenCelliD có cell trùng hoặc thiếu tọa độ:** cell của các nhà mạng khác nhau đặt cùng vị trí là các trạm riêng. Cell cùng nhà mạng trong bán kính 50 m gộp thành một trạm. Dòng thiếu tọa độ bị loại. Test nằm ở Task 3.

---

## Cấu trúc thư mục

```
REVWIC2026/
  .gitignore                      # data/raw/, data/cache/, .venv/, *.hef, .env
  sim/
    pyproject.toml                # package songsong, script `songsong`
    configs/
      baoyen_yagi.yaml            # vùng, kịch bản, seeds
      power.yaml                  # tham số công suất, ắc quy, link budget, có nguồn
    src/songsong/
      config.py                   # dataclass + nạp YAML
      types.py                    # Site, Mode, Region, CoverageMap, NetState, SimResult
      data/fetch.py               # tải DEM, WorldPop, OSM thôn; ghi MANIFEST
      data/sites.py               # OpenCelliD -> Site; sinh trạm tổng hợp
      radio/pathloss.py           # Hata + nhiễu xạ knife-edge trên mặt cắt DEM
      radio/coverage.py           # ma trận phủ trạm x ô
      depend.py                   # K1: dân số phủ, dân số chỉ một trạm phủ, gom theo thôn
      energy.py                   # công suất theo chế độ, ắc quy
      scenario.py                 # sinh kịch bản mất điện, thời điểm có điện hoặc máy phát
      simulate.py                 # vòng lặp mô phỏng
      metrics.py                  # dân-giờ, người tối quá 24 giờ, thời gian về 90%
      policies/{base,b0_independent,b1_static,b2_rotation,greedy}.py
      runner.py                   # Monte Carlo, bảng kết quả
      report.py                   # hình và bảng cho hồ sơ
      cli.py
    tests/                        # mỗi module một file test_*.py
  edge/
    pi_power_bench.py             # chạy trên Pi 5
    tests/test_pi_power_bench.py
    results/                      # JSON đo trên Pi
  data/MANIFEST.md                # URL, ngày tải, sha256 từng tệp
  dossier/
    interview_guide.md, evidence_log.md
    wic02_draft.md, video_script.md
    figures/                      # hình xuất từ report.py
```

---

### Task 1: Repo, môi trường, cấu hình

**Files:**
- Create: `REVWIC2026/.gitignore`, `sim/pyproject.toml`, `sim/src/songsong/__init__.py`, `sim/src/songsong/types.py`, `sim/src/songsong/config.py`, `sim/configs/baoyen_yagi.yaml`, `sim/configs/power.yaml`
- Test: `sim/tests/test_config.py`

**Interfaces:**
- Produces:
  - `class Mode(enum.IntEnum)`: `OFF=0`, `COVERAGE_ONLY=1` (một sóng mang LTE băng thấp, 5G tắt), `NR_NES=2` (đủ lớp, NR ở trạng thái tiết kiệm), `FULL=3`.
  - `@dataclass(frozen=True) Site(site_id: str, operator: str, lon: float, lat: float, height_m: float, layers: tuple[str, ...], hardened: bool, synthetic: bool)`. `layers` lấy từ `{"LTE900","LTE1800","LTE2100","NR700","NR2600","NR3500"}`.
  - `@dataclass(frozen=True) Region(name: str, bbox: tuple[float,float,float,float], cell_m: int)`.
  - `load_config(path: Path) -> Config` với `Config.region: Region`, `Config.power: PowerParams`, `Config.scenario: ScenarioParams`, `Config.seeds: list[int]`.

- [ ] **Step 1:** `git init` trong `REVWIC2026/`. Tạo `.gitignore` như cấu trúc thư mục. `uv init --package sim`, thêm các dependency trong Tech Stack. `uv run pytest` chạy được (0 test).
- [ ] **Step 2: Viết test lỗi**

```python
def test_load_baoyen_config():
    cfg = load_config(Path("configs/baoyen_yagi.yaml"))
    assert cfg.region.bbox == (104.25, 22.10, 104.65, 22.45)
    assert cfg.region.cell_m == 100
    assert cfg.scenario.horizon_h == 72 and cfg.scenario.dt_h == 0.25
    assert len(cfg.seeds) == 50

def test_power_yaml_has_sources():
    cfg = load_config(Path("configs/baoyen_yagi.yaml"))
    for key, entry in cfg.power.sources.items():
        assert entry.strip(), f"thiếu nguồn cho {key}"
```

- [ ] **Step 3:** Chạy `uv run pytest tests/test_config.py -v`. Kỳ vọng FAIL (`load_config` chưa có).
- [ ] **Step 4:** Viết `types.py`, `config.py` và hai YAML. Giá trị khởi đầu của `power.yaml`, mỗi khóa có một dòng `sources:` tương ứng:

  | Khóa | Giá trị | Nguồn hoặc lý do |
  |---|---|---|
  | `lte_sector_w` (một sóng mang, tải thấp) | 250 | Giả định, sẽ phân tích độ nhạy |
  | `nr_aau_w_full` | 1000 | Huawei: AAU 64T64R tối đa 1–1,4 kW |
  | `nr_nes_factor` | 0.72 | Bản nháp TR 38.864, A-4 trung bình 27,7% |
  | `sectors_per_site` | 3 | |
  | `site_overhead_w` (truyền dẫn, điều khiển, làm mát tối thiểu) | 300 | |
  | `battery_wh` | 9600 | 48 V × 200 Ah |
  | `battery_dod` | 0.7 | Vallero et al. 2026 dùng DoD 70% |
  | `initial_soc` | uniform(0.6, 1.0) | Ắc quy cũ, tình trạng không rõ |
  | `eirp_dbm` | 59 | Giả định |
  | `rx_threshold_dbm` | -110 | Ngưỡng RSRP-tương-đương, giả định |
  | `ue_height_m` | 1.5 | |
  | `default_site_height_m` | 30 | |

- [ ] **Step 5:** Chạy lại test. Kỳ vọng PASS.
- [ ] **Step 6:** Commit `chore: scaffold songsong sim package and configs`.

### Task 2: Tải dữ liệu mở và ghi MANIFEST

**Files:**
- Create: `sim/src/songsong/data/fetch.py`, `REVWIC2026/data/MANIFEST.md`
- Test: `sim/tests/test_fetch.py`

**Interfaces:**
- Consumes: `Region` (Task 1).
- Produces:
  - `fetch_dem(region, out_dir) -> Path`: GeoTIFF Copernicus GLO-30 cắt theo bbox, từ bucket công khai `https://copernicus-dem-30m.s3.amazonaws.com/` (tile `Copernicus_DSM_COG_10_N22_00_E104_00_DEM`).
  - `fetch_population(region, out_dir) -> Path`: WorldPop VNM 2020 constrained 100 m, cắt theo bbox.
  - `fetch_hamlets(region, out_dir) -> Path`: GeoJSON điểm `place=village|hamlet|isolated_dwelling` qua Overpass.
  - `record_manifest(path: Path, url: str, manifest: Path) -> None`: ghi URL, ngày, sha256.
  - Cả ba hàm `fetch_*` cache: tệp đã có thì không tải lại.

- [ ] **Step 1: Viết test lỗi**, dùng `tmp_path` và mock tải, không gọi mạng:

```python
def test_record_manifest_appends_sha256(tmp_path):
    f = tmp_path / "a.tif"; f.write_bytes(b"abc")
    m = tmp_path / "MANIFEST.md"
    record_manifest(f, "https://x/a.tif", m)
    assert "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" in m.read_text()

def test_fetch_is_cached(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(fetch, "_download", lambda url, dst: calls.append(url) or dst.write_bytes(b"x"))
    fetch_dem(REGION, tmp_path); fetch_dem(REGION, tmp_path)
    assert len(calls) == 1
```

- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết `fetch.py`. Cắt raster bằng `rasterio.mask` theo bbox.
  - URL WorldPop: tra trên hub.worldpop.org cho VNM 2020 constrained 100 m, ghi URL chính xác vào MANIFEST. Không đoán đường dẫn: nếu URL không tải được thì dừng và báo.
  - Overpass dùng User-Agent chung `songsong-research`, không chứa thông tin cá nhân.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5: Chạy thật** `uv run songsong fetch --config configs/baoyen_yagi.yaml`. Kiểm tra:
  - DEM có độ cao trong khoảng 50–2500 m;
  - tổng dân số trong bbox là số dương, ghi vào MANIFEST để đối chiếu sau;
  - số điểm thôn khác 0.
- [ ] **Step 6:** Commit `feat: fetch open DEM, population and hamlet data with manifest`.

### Task 3: Trạm phát sóng (OpenCelliD + tổng hợp)

**Files:**
- Create: `sim/src/songsong/data/sites.py`
- Test: `sim/tests/test_sites.py`, `sim/tests/fixtures/ocid_sample.csv`

**Interfaces:**
- Consumes: `Site`, `Region`.
- Produces:
  - `load_opencellid(csv_path: Path, region: Region) -> list[Site]`
  - `synthesize_nr_layers(sites, nr_fraction: dict[str, float], rng) -> list[Site]`
  - `synthesize_hardened(sites, hamlet_points, rng) -> list[Site]`: đánh dấu ít nhất một trạm kiên cố cho mỗi cụm thôn, theo Thông tư 14 Điều 11.2.b.
  - `synthesize_sites(region, population, n_per_operator: dict[str,int], rng) -> list[Site]`: dự phòng khi chưa có token OpenCelliD.

Mã mạng MCC 452: `"01"` → `"MobiFone"`, `"02"` → `"VNPT"`, `"04"` → `"Viettel"`. Mạng khác bỏ qua.

- [ ] **Step 1: Viết test lỗi** với fixture CSV theo định dạng OpenCelliD (`radio,mcc,net,area,cell,unit,lon,lat,range,samples,changeable,created,updated,averageSignal`):

```python
def test_merge_same_operator_within_50m():
    sites = load_opencellid(FIX, REGION)
    viettel = [s for s in sites if s.operator == "Viettel"]
    assert len(viettel) == 2          # fixture: 3 cell Viettel, 2 trong 50 m

def test_colocated_different_operators_are_separate():
    sites = load_opencellid(FIX, REGION)
    at_pt = [s for s in sites if abs(s.lon-104.40) < 1e-4 and abs(s.lat-22.30) < 1e-4]
    assert {s.operator for s in at_pt} == {"Viettel", "VNPT"}

def test_rows_without_coordinates_dropped():
    assert all(math.isfinite(s.lon) and math.isfinite(s.lat) for s in load_opencellid(FIX, REGION))

def test_lte_band_mapped_to_layer():
    assert all(set(s.layers) <= {"LTE900","LTE1800","LTE2100"} for s in load_opencellid(FIX, REGION))
```

- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết `sites.py`.
  - Gộp cell bằng DBSCAN, `eps=50 m` trong UTM 48N, mỗi nhà mạng riêng.
  - OpenCelliD không có băng tần, nên gán `LTE1800` mặc định và thêm `LTE900` cho trạm ở vùng dân thưa. Ghi rõ đây là giả định.
  - Mọi trạm hoặc lớp sinh tổng hợp có `synthetic=True`.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5: Chạy thật.**
  - Có token: `OPENCELLID_TOKEN=... uv run songsong sites --config ...`.
  - Chưa có token: chạy `--synthetic`, và ghi rõ trong `data/MANIFEST.md` rằng trạm là dữ liệu tổng hợp.
  - Ghi số trạm theo nhà mạng vào MANIFEST.
- [ ] **Step 6:** Commit `feat: build per-operator sites from OpenCelliD with synthetic fallback`.

### Task 4: Suy hao đường truyền và ma trận phủ

**Files:**
- Create: `sim/src/songsong/radio/pathloss.py`, `sim/src/songsong/radio/coverage.py`
- Test: `sim/tests/test_pathloss.py`, `sim/tests/test_coverage.py`

**Interfaces:**
- Consumes: `Site`, `Region`, DEM, dân số (Task 2), `PowerParams` (link budget).
- Produces:
  - `hata_rural_db(f_mhz: float, d_km: float, hb_m: float, hm_m: float) -> float`
  - `knife_edge_j_db(v: float) -> float`
  - `profile_diffraction_db(profile_m: np.ndarray, d_m: np.ndarray, f_mhz: float, h_tx_m: float, h_rx_m: float) -> float`: một cạnh nhọn chính (điểm có v lớn nhất), theo ITU-R P.526.
  - `@dataclass CoverageMap(cov: np.ndarray[bool] (n_sites, n_cells), pop: np.ndarray[float] (n_cells,), hamlet: np.ndarray[int] (n_cells,), site_ids: list[str])`
  - `build_coverage(sites, dem_path, pop_path, hamlets_path, params, layer="LTE900") -> CoverageMap`: dùng lớp phủ băng thấp, vì khi mất điện chỉ lớp phủ quyết định có sóng hay không. Ô thuộc thôn gần nhất (Voronoi theo điểm thôn).

- [ ] **Step 1: Viết test lỗi**

```python
def test_knife_edge_j_at_zero():
    assert knife_edge_j_db(0.0) == pytest.approx(6.03, abs=0.02)

def test_knife_edge_negligible_below_threshold():
    assert knife_edge_j_db(-0.8) == 0.0

def test_flat_profile_has_no_diffraction():
    d = np.linspace(0, 5000, 101); z = np.zeros_like(d)
    assert profile_diffraction_db(z, d, 900, 30, 1.5) == 0.0

def test_ridge_blocks_more_than_flat():
    d = np.linspace(0, 5000, 101); z = np.zeros_like(d); z[50] = 200
    assert profile_diffraction_db(z, d, 900, 30, 1.5) > 15

def test_hata_increases_with_distance():
    assert hata_rural_db(900, 5, 30, 1.5) > hata_rural_db(900, 1, 30, 1.5)

def test_coverage_shape_and_dtype(tiny_inputs):
    cm = build_coverage(*tiny_inputs)
    assert cm.cov.dtype == bool and cm.cov.shape == (len(cm.site_ids), cm.pop.size)
```

- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết hai module.
  - Hata nông thôn mở: Hata đô thị nhỏ trừ `4.78(log f)^2 − 18.33 log f + 40.94`.
  - `J(v) = 6.9 + 20 log10(sqrt((v−0.1)^2+1) + v − 0.1)` khi `v > −0.78`, ngược lại bằng 0.
  - Chỉ xét ô trong bán kính 15 km quanh trạm. Nếu chạy quá 10 phút trên Mac thì vector hóa mặt cắt; giữ nguyên kết quả.
  - Lưu `CoverageMap` vào `data/cache/coverage_<hash>.npz`.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5: Chạy thật cho Bảo Yên.** In ra tỷ lệ dân số được phủ khi mọi trạm đều chạy. Kỳ vọng trong khoảng 70–99%. Nếu ngoài khoảng này, kiểm tra ngưỡng thu và chiều cao trạm trước khi đi tiếp; ghi kết quả vào `data/MANIFEST.md`.
- [ ] **Step 6:** Commit `feat: terrain-aware coverage map with Hata and knife-edge diffraction`.

### Task 5: Mô hình công suất và ắc quy

**Files:**
- Create: `sim/src/songsong/energy.py`
- Test: `sim/tests/test_energy.py`

**Interfaces:**
- Consumes: `Site`, `Mode`, `PowerParams`.
- Produces:
  - `site_power_w(site: Site, mode: Mode, p: PowerParams) -> float`
  - `step_battery(soc_wh: np.ndarray, power_w: np.ndarray, dt_h: float, floor_wh: np.ndarray) -> tuple[np.ndarray, np.ndarray]`: trả về `(soc_mới, còn_sống)`. SoC không xuống dưới `floor_wh = battery_wh * (1 - dod)`. Trạm chạm sàn trong bước này thì `còn_sống=False` từ bước này.

- [ ] **Step 1: Viết test lỗi**

```python
def test_off_draws_zero():
    assert site_power_w(SITE_LTE_NR, Mode.OFF, P) == 0.0

def test_mode_ordering():
    w = [site_power_w(SITE_LTE_NR, m, P) for m in (Mode.COVERAGE_ONLY, Mode.NR_NES, Mode.FULL)]
    assert w[0] < w[1] < w[2]

def test_full_with_nr_matches_params():
    # 300 + 3*250 + 3*1000 = 4050 W
    assert site_power_w(SITE_LTE_NR, Mode.FULL, P) == pytest.approx(4050)

def test_lte_only_site_nr_nes_equals_full():
    assert site_power_w(SITE_LTE, Mode.NR_NES, P) == site_power_w(SITE_LTE, Mode.FULL, P)

def test_battery_never_below_floor_and_dies():
    soc, alive = step_battery(np.array([3000.0]), np.array([4050.0]), 0.25, np.array([2880.0]))
    assert soc[0] == pytest.approx(2880.0) and not alive[0]
```

- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết `energy.py`.
  - `COVERAGE_ONLY = overhead + 1 sector LTE`.
  - `NR_NES = overhead + sectors·lte + sectors·nr_aau·nr_nes_factor`.
  - `FULL = overhead + sectors·lte + sectors·nr_aau`.
  - Trạm không có lớp NR thì phần NR bằng 0.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5:** Commit `feat: per-mode site power and battery model`.

### Task 6: Kịch bản, bộ mô phỏng, chỉ số

**Files:**
- Create: `sim/src/songsong/scenario.py`, `sim/src/songsong/simulate.py`, `sim/src/songsong/metrics.py`, `sim/src/songsong/policies/base.py`
- Test: `sim/tests/test_simulate.py`, `sim/tests/test_metrics.py`

**Interfaces:**
- Consumes: `CoverageMap`, `Site`, `site_power_w`, `step_battery`.
- Produces:
  - `@dataclass Scenario(horizon_h: float, dt_h: float, grid_restore_h: np.ndarray, generator_arrival_h: np.ndarray, initial_soc_wh: np.ndarray)`: mỗi mảng có độ dài `n_sites`; `np.inf` nghĩa là không đến trong chân trời.
  - `sample_scenario(sites, params: ScenarioParams, rng) -> Scenario`:
    - `grid_restore_h ~ Uniform(24, 96)`;
    - máy phát đến với xác suất 0.3 cho mỗi trạm tại `Uniform(12, 60)` giờ;
    - trạm kiên cố có điện lưới ưu tiên (`grid_restore_h` nhân 0.5).
    - Đây là các giả định của vòng 1. Hậu cần được tối ưu thật ở vòng 2.
  - `@dataclass NetState(t_h: float, soc_wh: np.ndarray, alive: np.ndarray, powered: np.ndarray)`
  - `class Policy(Protocol): name: str; def decide(self, state: NetState) -> np.ndarray` (mảng `Mode` theo trạm).
  - `simulate(cmap, sites, scen, policy, p) -> SimResult` với `SimResult(t_h: np.ndarray, connected_pop: np.ndarray, hamlet_connected: np.ndarray[bool] (n_steps, n_hamlets), modes: np.ndarray (n_steps, n_sites), baseline_pop: float)`.
  - `people_hours(r) -> float`, `people_dark_over(r, hours=24.0) -> float`, `hamlets_dark_over(r, hours=24.0) -> int`, `time_to_fraction(r, frac=0.9) -> float`.

Quy tắc của bộ mô phỏng:
- Ô có liên lạc khi có **ít nhất một** trạm của **bất kỳ** nhà mạng nào phủ nó, đang chạy (`mode != OFF`) và còn sống. Lý do: roaming theo Thông tư 14 Điều 9.1.g.
- Trạm có điện lưới hoặc máy phát (`powered`) bị ghi đè thành `FULL`, không tốn ắc quy.
- Chỉ số chỉ tính trên các ô được phủ khi mọi trạm đều chạy (`baseline_pop`).

- [ ] **Step 1: Viết test lỗi** trên lưới nhỏ cố định: 3 trạm, 4 ô, dân số `[100, 50, 0, 30]`. Ô 3 không trạm nào phủ.

```python
def test_uncovered_cell_excluded_from_baseline(tiny):
    r = simulate(*tiny, policy=AllFull(), p=P)
    assert r.baseline_pop == 150.0            # ô 3 không tính, ô 2 dân số 0

def test_powered_site_forced_full(tiny_powered):
    r = simulate(*tiny_powered, policy=AllOff(), p=P)
    assert (r.modes[:, 0] == Mode.FULL).all()

def test_roaming_any_operator_connects(tiny):
    r = simulate(*tiny, policy=OnlySite(1), p=P)   # trạm 1 nhà mạng khác vẫn phủ ô 0
    assert r.connected_pop[0] >= 100

def test_people_hours_constant_connection():
    r = fake_result(connected=[150.0]*8, dt_h=0.25)
    assert people_hours(r) == pytest.approx(300.0)

def test_people_dark_over_24h():
    r = fake_hamlet_result(dark_hours={0: 30.0, 1: 10.0}, pop={0: 80, 1: 70})
    assert people_dark_over(r, 24.0) == 80
```

- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết bốn module. Vòng lặp: mỗi bước gọi `policy.decide`, áp ghi đè, tính công suất, gọi `step_battery`, rồi tính ô có liên lạc.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5:** Commit `feat: outage scenario, simulator with roaming, and people-hours metrics`.

### Task 7: Bốn chính sách

**Files:**
- Create: `sim/src/songsong/policies/b0_independent.py`, `b1_static.py`, `b2_rotation.py`, `greedy.py`
- Test: `sim/tests/test_policies.py`

**Interfaces:**
- Consumes: `Policy`, `NetState`, `CoverageMap`, `Site`, `site_power_w`.
- Produces:
  - `B0Independent()`: mọi trạm `FULL` tới khi cạn. Đây là thực tế hiện nay.
  - `B1Static()`: mọi trạm `COVERAGE_ONLY`.
  - `B2ManualRotation(sites, block_h=6.0, on_mode=Mode.COVERAGE_ONLY)`: luân phiên bằng tay. Các nhà mạng lần lượt giữ lượt `block_h` giờ theo thứ tự cố định `["Viettel","VNPT","MobiFone"]`. Trạm của nhà mạng đang giữ lượt chạy `on_mode`, các trạm khác `OFF`. Nhà mạng không có trạm trong vùng bị bỏ qua lượt.
    - `on_mode=Mode.FULL` mô phỏng luân phiên bật hoặc tắt nguyên trạm (tên `B2-site`).
    - `on_mode=Mode.COVERAGE_ONLY` là luân phiên có tắt lớp 5G (tên `B2`).
    - Chênh lệch giữa hai biến thể là **giá trị của việc điều khiển theo lớp mạng**. Phỏng vấn ở Task 10 xác nhận thực tế nhà mạng đang làm theo biến thể nào.
  - `SongSongGreedy(cmap, sites, p, reserve_h=6.0)`: phiên bản v0 của Sóng Sống.

Thuật toán `SongSongGreedy.decide` (signature không tự quyết định được, nên ghi rõ):

```
uncovered = tập ô có dân (pop > 0) trong baseline
chosen = []
candidates = trạm còn sống, chưa có điện
lặp:
  với mỗi trạm s trong candidates:
    gain(s) = tổng dân số các ô trong uncovered mà s phủ
    life(s) = (soc - floor) / power(s, COVERAGE_ONLY)          # giờ
    score(s) = gain(s) * min(1, life(s)/reserve_h) / power(s, COVERAGE_ONLY)
  dừng nếu max gain == 0
  chọn s* có score lớn nhất, thêm vào chosen, bỏ các ô s* phủ khỏi uncovered
trạm trong chosen -> COVERAGE_ONLY, trạm còn lại -> OFF
```

Ý nghĩa: ưu tiên trạm phủ nhiều người chưa có sóng, trên mỗi watt, và nhường cho trạm còn nhiều ắc quy. Luân phiên tự nảy sinh khi ắc quy các trạm chênh nhau.

- [ ] **Step 1: Viết test lỗi**

```python
def test_b2_skips_operator_without_sites():
    sites = [mk_site("a", "Viettel"), mk_site("b", "VNPT")]        # không có MobiFone
    pol = B2ManualRotation(sites, block_h=6.0)
    assert pol.decide(state_at(t_h=12.0)).tolist() == [Mode.COVERAGE_ONLY, Mode.OFF]  # lượt 3 quay về Viettel

def test_b2_rotates_every_block():
    pol = B2ManualRotation(SITES_2OP, block_h=6.0)
    assert pol.decide(state_at(0.0))[0] == Mode.COVERAGE_ONLY
    assert pol.decide(state_at(6.0))[0] == Mode.OFF

def test_greedy_prefers_sole_server():
    # trạm 0 phủ một mình thôn 300 người; trạm 1 và 2 phủ chồng nhau thôn 200 người
    modes = SongSongGreedy(CMAP_SOLE, SITES3, P).decide(full_battery_state(3))
    assert modes[0] == Mode.COVERAGE_ONLY and (modes[1:] == Mode.COVERAGE_ONLY).sum() == 1

def test_greedy_prefers_fuller_battery_among_redundant():
    st = state_with_soc([9600, 9600, 4000])
    modes = SongSongGreedy(CMAP_SOLE, SITES3, P).decide(st)
    assert modes[1] == Mode.COVERAGE_ONLY and modes[2] == Mode.OFF

def test_greedy_never_selects_dead_site():
    st = full_battery_state(3); st.alive[0] = False
    assert SongSongGreedy(CMAP_SOLE, SITES3, P).decide(st)[0] == Mode.OFF
```

- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết bốn chính sách.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5:** Commit `feat: baseline policies and Song Song greedy rotation v0`.

### Task 8: Monte Carlo, bảng kết quả, hình cho hồ sơ

**Files:**
- Create: `sim/src/songsong/runner.py`, `sim/src/songsong/report.py`, `sim/src/songsong/cli.py`, `sim/src/songsong/depend.py`
- Test: `sim/tests/test_runner.py`, `sim/tests/test_depend.py`

**Interfaces:**
- Consumes: mọi thứ ở trên.
- Produces:
  - `sole_server_pop(cmap) -> np.ndarray` (n_sites,): dân số mà **chỉ** trạm đó phủ.
  - `run_experiment(cfg, policies, seeds) -> pd.DataFrame` với cột `seed, policy, people_hours, people_dark_24h, hamlets_dark_24h, t90_h`.
  - `summarize(df) -> pd.DataFrame`: trung bình và khoảng tin cậy 95% (bootstrap 2000 lần, seed 0) theo chính sách, kèm % chênh so với B2.
  - `report.make_figures(cfg, df, out_dir)` xuất:
    - `fig_dependency_map.png`: bản đồ trạm, tô theo `sole_server_pop`, có ghi công OpenCelliD;
    - `fig_connected_over_time.png`: đường dân số có liên lạc theo giờ của 4 chính sách, seed trung vị;
    - `table_round1.csv` / `.md`.
  - CLI: `songsong run --config configs/baoyen_yagi.yaml --out results/round1/`.

- [ ] **Step 1: Viết test lỗi**

```python
def test_sole_server_pop(tiny_cmap):
    assert sole_server_pop(tiny_cmap).tolist() == [100.0, 0.0, 0.0]

def test_run_is_deterministic(tiny_cfg):
    a = run_experiment(tiny_cfg, POLICIES, seeds=[1, 2])
    b = run_experiment(tiny_cfg, POLICIES, seeds=[1, 2])
    pd.testing.assert_frame_equal(a, b)

def test_summary_has_delta_vs_b2(tiny_cfg):
    s = summarize(run_experiment(tiny_cfg, POLICIES, seeds=[1, 2, 3]))
    assert "delta_vs_B2_pct" in s.columns and s.loc["B2", "delta_vs_B2_pct"] == 0.0
```

- [ ] **Step 2:** Chạy test. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết bốn module.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5: Chạy thật**: `uv run songsong run --config configs/baoyen_yagi.yaml --out results/round1/`, 50 seed. Ghi vào `results/round1/README.md`:
  - lệnh đã chạy;
  - commit hash;
  - thời gian chạy;
  - bảng tóm tắt;
  - **một đoạn ghi trung thực**: Sóng Sống v0 hơn, bằng hay thua B2 bao nhiêu, và vì sao.

  Nếu v0 không hơn B2 thì **không chỉnh tham số cho đẹp số**: báo kết quả thật và ghi giả thuyết vào mục "kế hoạch kiểm chứng" của hồ sơ.
- [ ] **Step 5b: Thêm biến thể `B2-site`** (`on_mode=Mode.FULL`) vào danh sách chính sách. Bảng kết quả có 5 dòng: B0, B1, B2-site, B2, Sóng Sống v0.
- [ ] **Step 6: Độ nhạy.** Chạy lại với `lte_sector_w` ∈ {150, 400} và `battery_wh` ∈ {4800, 19200}. Thêm vào `table_round1.md` một dòng cho biết kết luận có đổi chiều không.
- [ ] **Step 7:** Commit `feat: monte carlo runner, round-1 results and figures`.

### Task 9: Đo điện năng mỗi lần suy luận trên Pi 5 + Hailo-8L

Chạy song song với Task 2–8. Cần phần cứng.

**Files:**
- Create: `REVWIC2026/edge/pi_power_bench.py`, `REVWIC2026/edge/tests/test_pi_power_bench.py`, `REVWIC2026/edge/results/pi5-hailo8l-<date>.json`
- Tham khảo, không sửa: `UAV_Competition_NCKH/edge/src/uav_edge/hailo_compile.py` (đã hỗ trợ target `hailo8l`), `UAV_Competition_NCKH/edge/hailo/README.md`

**Interfaces:**
- Produces:
  - `parse_pmic(text: str) -> dict[str, tuple[float, float]]`: tên rail → (V, A). Gộp các dòng `NAME current(n)=XA` và `NAME volt(n)=XV` của `vcgencmd pmic_read_adc`.
  - `total_power_w(rails) -> float`: tổng V·A của các rail có đủ cả hai giá trị.
  - CLI `python pi_power_bench.py --hef <path> --idle-s 60 --active-s 120 --out <json>`.
  - JSON đầu ra gồm: `idle_w_mean`, `active_w_mean`, `fps`, `j_per_inference = (active_w_mean − idle_w_mean)/fps`, `hailort_version`, `hef_sha256`, `soc_temp_c_max`, `throttled`.

- [ ] **Step 1: Viết test lỗi** trên Mac với chuỗi mẫu:

```python
SAMPLE = """ VDD_CORE_A current(7)=2.00000000A
 VDD_CORE_V volt(15)=0.80000000V
 EXT5V_V volt(24)=5.10000000V
"""

def test_parse_pmic_pairs_volt_and_current():
    rails = parse_pmic(SAMPLE)
    assert rails["VDD_CORE"] == (0.8, 2.0)

def test_total_power_ignores_unpaired_rails():
    assert total_power_w(parse_pmic(SAMPLE)) == pytest.approx(1.6)
```

- [ ] **Step 2:** Chạy `uv run pytest edge/tests -v`. Kỳ vọng FAIL.
- [ ] **Step 3:** Viết `pi_power_bench.py`.
  - Lấy mẫu `vcgencmd pmic_read_adc` 5 Hz ở một luồng riêng.
  - Tải suy luận chạy bằng `hailortcli benchmark --hef <path> -t <active_s>`, đọc FPS từ đầu ra.
- [ ] **Step 4:** Chạy test. Kỳ vọng PASS.
- [ ] **Step 5: Chuẩn bị Pi** trên **thẻ nhớ riêng**, để giữ thẻ đang chạy stack Hailo-10H của dự án UAV.
  - Cài Raspberry Pi OS 64-bit, rồi `sudo apt install hailo-all` (dòng Hailo-8/8L), rồi khởi động lại.
  - `hailortcli fw-control identify` phải báo `HAILO8L`.
- [ ] **Step 6: Đo** với một HEF segmentation có sẵn cho `hailo8l` trong Hailo Model Zoo (ví dụ `yolov8n_seg`). Đúng phiên bản HailoRT đã cài, không lấy HEF lệch phiên bản.
  - Ghi JSON vào `edge/results/`.
  - Chạy lại một lần trên Jetson Orin bằng chính quy trình đo của dự án `edge-multimodal-budget`, để có số tham chiếu.
  - Ghi cả hai số vào `results/round1/README.md`.
- [ ] **Step 7: Chụp ảnh và quay clip 15 giây** camera nhìn mô hình tủ thiết bị có vạch nước (hộp nhựa và thước dán), để dùng cho video. Ước lượng mực nước thật thuộc vòng 2; ở vòng 1 chỉ khẳng định số đo năng lượng.
- [ ] **Step 8:** Commit `feat: pi5 hailo-8l per-inference energy bench`.

### Task 10: Bằng chứng người dùng (đội thực hiện)

**Files:**
- Create: `REVWIC2026/dossier/interview_guide.md`, `REVWIC2026/dossier/evidence_log.md`

- [ ] **Step 1:** Viết `interview_guide.md`. Hai bộ câu hỏi, mỗi bộ tối đa 8 câu:
  - **Kỹ sư vận hành trạm hoặc NOC của nhà mạng:**
    - Trạm vùng núi giữ được bao nhiêu giờ trên ắc quy?
    - Phát sóng luân phiên được quyết định thế nào, ai quyết, dựa vào gì?
    - Hãng thiết bị hay nhà mạng có công cụ tự động nào chưa?
    - Lớp 5G có được tắt khi mất điện không?
    - Tiếp tế nhiên liệu được điều phối ra sao?
  - **Cán bộ phòng chống thiên tai xã:**
    - Lần mất sóng gần nhất kéo dài bao lâu?
    - Làm sao biết thôn nào còn sóng?
    - Cần thông tin gì, trước bao nhiêu giờ?
- [ ] **Step 2:** *(Dời sang trước bán kết theo quyết định của đội 07/12; vòng 1 dùng bằng chứng công khai.)* Phỏng vấn ít nhất 2 kỹ sư nhà mạng và 1 cán bộ xã. Mỗi buổi ghi vào `evidence_log.md`: ngày, vai trò, đơn vị (ẩn danh nếu được yêu cầu), câu trả lời chính, câu trích dẫn được phép dùng, và có đồng ý dùng trong hồ sơ hay không.
- [ ] **Step 3:** Nếu kỹ sư xác nhận đã có công cụ tự động tương tự thì báo ngay, để định vị lại theo mục 10 của bản thiết kế **trước khi viết hồ sơ**.
- [ ] **Step 4:** Commit `docs: interview guide and evidence log`.

### Task 11: Thuyết minh WIC-02, đơn WIC-01, video

**Files:**
- Create: `REVWIC2026/dossier/wic02_draft.md`, `REVWIC2026/dossier/video_script.md`, `REVWIC2026/dossier/WIC-02_TelcoAlive.docx`, `REVWIC2026/dossier/WIC-01_SongSong.docx`

- [ ] **Step 1: Viết `wic02_draft.md`** theo đúng 9 mục của mẫu WIC-02. Ngân sách trang:

  | Mục | Ngân sách |
  |---|---|
  | Bìa | 0,5 trang |
  | 2. Vấn đề và người dùng | 0,75 |
  | 3. Khoảng trống | 0,5 |
  | 4. Giải pháp và kiến trúc (một sơ đồ) | 0,75 |
  | 5. Vai trò 5G | 0,75 |
  | 6. Tác động và khả thi | 0,5 |
  | 7. Kiểm chứng 30–90 ngày | 0,5 |
  | 8–9. Minh chứng, đóng góp, tuyên bố | 0,75 |

  Bìa có:
  - **5 từ khóa:** "phát sóng luân phiên; roaming khẩn cấp; tiết kiệm năng lượng 5G NR; AI biên; liên lạc thiên tai";
  - **giá trị đề xuất trong một câu** (bản nháp): "Khi bão lũ cắt điện, Sóng Sống lập lịch phát sóng luân phiên liên nhà mạng để giữ liên lạc cho nhiều người nhất, lâu nhất, đo bằng số dân-giờ còn sóng ở từng thôn."

  Mục 5 trả lời đủ 3 câu hỏi bắt buộc theo mục 5 của bản thiết kế. Mọi con số đều trích từ `research-2026-12-07.md` hoặc `results/round1/`.
- [ ] **Step 2: Tự chấm** theo bảng điểm vòng 1 (15/15/15/15/15/10/10/5). Với mỗi tiêu chí, ghi câu trong bản nháp đáp ứng nó. Tiêu chí nào chưa có câu thì sửa.
- [ ] **Step 3: Chuyển sang docx** bằng skill `anthropic-skills:docx`, đổ nội dung vào mẫu WIC-02 gốc, giữ định dạng mẫu.
  - Xuất PDF và kiểm tra **≤ 5 trang kể cả bìa**. *(07/12: Word cho đếm 5 trang, 2.219 từ; thêm 12 dòng cuối thì sang trang 6, tức còn khoảng 11 dòng trống.)*
  - Điền mẫu WIC-01 bằng thông tin đội do đội cung cấp.
- [ ] **Step 4: Viết `video_script.md`**, 150 giây, 5 cảnh:
  1. (0–25 s) Yagi, 6.285 trạm tắt vì mất điện; thuyền chở xăng ở Thái Nguyên.
  2. (25–50 s) Luân phiên bằng tay hôm nay, và câu hỏi của Bộ: "thôn nào còn sóng?".
  3. (50–95 s) Bản đồ phụ thuộc và đường dân số có liên lạc của 4 chính sách, từ hình của Task 8.
  4. (95–125 s) Pi 5 + Hailo-8L đo điện năng mỗi lần suy luận; mô hình tủ có vạch nước.
  5. (125–150 s) Kế hoạch vòng 2 và lời cảm ơn.
- [ ] **Step 5:** Quay và dựng video, rồi kiểm tra thời lượng trong khoảng 120–180 giây. Tải lên ở chế độ không công khai nhưng ai có link cũng xem được, và ghi link vào mục 8 của WIC-02.
- [ ] **Step 6:** Commit `docs: round-1 dossier, registration and video script`.

### Task 12: Kiểm tra cuối và nộp

- [ ] **Step 1:** Chạy lại từ đầu trên máy sạch: `git clone` → `uv sync` → `uv run pytest` → `uv run songsong run ...`. Bảng kết quả phải trùng `results/round1/table_round1.md` từng số.
- [ ] **Step 2:** Đối chiếu từng con số trong WIC-02 với nguồn của nó. Số nào không có nguồn thì bỏ.
- [ ] **Step 3:** Repo công khai, hoặc link chia sẻ được ghi ở mục 8. Kiểm tra `git log` và các tệp không chứa token hay thông tin cá nhân.
- [ ] **Step 4:** Nộp trên www.revwic.vn trước **29/12/2026**. Lưu ảnh chụp xác nhận nộp vào `dossier/`.

---

## Lịch

| Ngày | Việc |
|---|---|
| 07–09/12 | Task 1, 2; đội xin token OpenCelliD; bắt đầu Task 10 |
| 10–13/12 | Task 3, 4 |
| 14–17/12 | Task 5, 6, 7 |
| 18–20/12 | Task 8; Task 9 xong (phỏng vấn dời sang trước bán kết) |
| 21–26/12 | Task 11 (bản nháp 23/12, docx 25/12, video 26/12) |
| 27–29/12 | Task 12, nộp |
| 30–31/12 | Dự phòng |
