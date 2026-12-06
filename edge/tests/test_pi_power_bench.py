import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pi_power_bench import fps_from_hailortcli, parse_pmic, summarize_bench, total_power_w  # noqa: E402

SAMPLE = """ VDD_CORE_A current(7)=2.00000000A
 VDD_CORE_V volt(15)=0.80000000V
 EXT5V_V volt(24)=5.10000000V
"""


def test_parse_pmic_pairs_volt_and_current():
    assert parse_pmic(SAMPLE)["VDD_CORE"] == (0.8, 2.0)


def test_total_power_ignores_unpaired_rails():
    assert total_power_w(parse_pmic(SAMPLE)) == pytest.approx(1.6)


def test_fps_parsed_from_hailortcli_output():
    out = "Running streaming benchmark...\nSummary\n  FPS     (hw_only)                 = 412.3\n  FPS     (streaming)               = 398.7\n"
    assert fps_from_hailortcli(out) == pytest.approx(398.7)


def test_j_per_inference_uses_increment_over_idle():
    s = summarize_bench(idle_w=[3.0, 3.0], active_w=[5.0, 5.0], fps=100.0)
    assert s["j_per_inference"] == pytest.approx(0.02)
    assert s["idle_w_mean"] == 3.0 and s["active_w_mean"] == 5.0


def test_external_meter_gives_total_board_j_per_inference():
    s = summarize_bench(idle_w=[3.0], active_w=[5.0], fps=100.0, external_idle_w=4.0, external_active_w=7.5)
    assert s["j_per_inference_external"] == pytest.approx(0.035)
    assert "PMIC" in s["note"]
