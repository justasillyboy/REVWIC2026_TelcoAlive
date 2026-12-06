from songsong.data import fetch
from songsong.data.fetch import fetch_dem, fetch_hamlets, record_manifest
from songsong.types import Region

REGION = Region("t", (104.25, 22.10, 104.65, 22.45), 100)


def test_record_manifest_appends_sha256(tmp_path):
    f = tmp_path / "a.tif"
    f.write_bytes(b"abc")
    m = tmp_path / "MANIFEST.md"
    record_manifest(f, "https://x/a.tif", m)
    text = m.read_text()
    assert "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" in text
    assert "https://x/a.tif" in text


def test_fetch_is_cached(tmp_path, monkeypatch):
    calls = []

    def fake(url, dst):
        calls.append(url)
        dst.write_bytes(b"x")

    monkeypatch.setattr(fetch, "_download", fake)
    fetch_dem(REGION, tmp_path)
    fetch_dem(REGION, tmp_path)
    assert len(calls) == 1


def test_dem_tiles_cover_bbox():
    assert fetch.dem_tile_names(Region("t", (104.9, 21.9, 105.1, 22.1), 100)) == [
        "Copernicus_DSM_COG_10_N21_00_E104_00_DEM",
        "Copernicus_DSM_COG_10_N21_00_E105_00_DEM",
        "Copernicus_DSM_COG_10_N22_00_E104_00_DEM",
        "Copernicus_DSM_COG_10_N22_00_E105_00_DEM",
    ]


def test_overpass_query_uses_bbox_in_lat_lon_order():
    q = fetch.overpass_query(REGION)
    assert "(22.1,104.25,22.45,104.65)" in q
    assert "hamlet" in q and "village" in q


def test_hamlets_fall_back_to_next_overpass_mirror(tmp_path, monkeypatch):
    tried = []

    class Resp:
        def __init__(self, ok):
            self.ok = ok

        def raise_for_status(self):
            if not self.ok:
                raise fetch.requests.HTTPError("502")

        def json(self):
            return {"elements": [{"type": "node", "id": 1, "lon": 104.3, "lat": 22.2,
                                  "tags": {"place": "hamlet", "name": "Thôn A"}}]}

    def fake_post(url, **kw):
        tried.append(url)
        return Resp(ok=len(tried) > 1)

    monkeypatch.setattr(fetch.requests, "post", fake_post)
    out = fetch_hamlets(REGION, tmp_path)
    assert len(tried) == 2 and tried[0] != tried[1]
    assert "Thôn A" in out.read_text(encoding="utf-8")


def test_hamlets_skip_mirror_returning_non_json(tmp_path, monkeypatch):
    calls = []

    class Resp:
        def __init__(self, good):
            self.good = good

        def raise_for_status(self):
            pass

        def json(self):
            if not self.good:
                raise fetch.requests.exceptions.JSONDecodeError("x", "<html>", 0)
            return {"elements": []}

    def fake_post(url, **kw):
        calls.append(url)
        return Resp(good=len(calls) > 1)

    monkeypatch.setattr(fetch.requests, "post", fake_post)
    fetch_hamlets(REGION, tmp_path)
    assert len(calls) == 2
