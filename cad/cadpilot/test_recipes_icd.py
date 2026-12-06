"""Automated pytest suite verifying all 14 Noah CadPilot recipes against CadLearning schema & NOMAD v2.4.0 ICD."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from cad.cadpilot.build_all_recipes import (  # noqa: E402
    EMBEDDED_CADLEARNING_DIR,
    TRACK_MODULES,
    _resolve_default_cadlearning_dir,
)
from cad.cadpilot.common import LEGACY_V23_PATTERNS, validate_recipe  # noqa: E402

ALL_RECIPES = [
    (track, mid, path)
    for track, items in TRACK_MODULES.items()
    for mid, _mod, path in items
]


@pytest.mark.parametrize("track,mid,path", ALL_RECIPES, ids=[f"{t}-{m}" for t, m, _ in ALL_RECIPES])
def test_recipe_schema_and_guardrails(track: str, mid: str, path: Path) -> None:
    assert path.exists(), f"Missing recipe JSON: {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    validate_recipe(data, expected_steps=8)


def test_unique_recipe_ids_and_total_count() -> None:
    assert len(ALL_RECIPES) == 14
    ids = [json.loads(path.read_text(encoding="utf-8"))["id"] for _, _, path in ALL_RECIPES]
    assert len(set(ids)) == 14, f"Duplicate recipe IDs found: {ids}"


def test_no_legacy_v23_numbers_in_recipes_or_guides() -> None:
    targets = [path for _, _, path in ALL_RECIPES]
    for pattern_dir in ("cad/envelopes", "cad/phase1b_actuator", "cad/phase2_leg_jig", "cad/phase3_chassis", "cad/modules"):
        targets.extend((REPO_ROOT / pattern_dir).rglob("*.md"))

    for file_path in targets:
        text = file_path.read_text(encoding="utf-8")
        for legacy in LEGACY_V23_PATTERNS:
            assert legacy not in text, f"Legacy v2.3 token '{legacy}' found in {file_path}"


def test_system_params_v24_cross_check() -> None:
    params = yaml.safe_load((REPO_ROOT / "contracts/system_params.yaml").read_text(encoding="utf-8"))
    assert params["version"] == "2.4.0"
    assert params["geometry_m"]["body_length_hip_to_hip"] == pytest.approx(0.408)
    assert params["geometry_m"]["body_width_hip_aa"] == pytest.approx(0.140)
    assert params["geometry_m"]["hip_aa_to_thigh_offset_d1"] == pytest.approx(0.039)
    assert params["geometry_m"]["thigh_length_l1"] == pytest.approx(0.160)
    assert params["geometry_m"]["calf_length_l2"] == pytest.approx(0.160)
    assert params["actuator_qdd"]["envelope_icd_mm"]["outer_diameter"] == pytest.approx(85.0)
    assert params["actuator_qdd"]["envelope_icd_mm"]["axial_length_body"] == pytest.approx(50.0)
    assert params["modport_v1"]["xyz_m"] == [0.030, 0.0, 0.052]

    # Verify key v2.4 numbers appear in their authoritative track recipes
    r2a1 = (REPO_ROOT / "cad/phase2_leg_jig/cadpilot/noah-2a1-hip-and-links.json").read_text(encoding="utf-8")
    assert "160.0" in r2a1 and "39.0" in r2a1

    r3b1 = (REPO_ROOT / "cad/phase3_chassis/cadpilot/noah-3b1-chassis-bulkheads.json").read_text(encoding="utf-8")
    assert "204.0" in r3b1 and "408.0" in r3b1 and "140.0" in r3b1

    r3b3 = (REPO_ROOT / "cad/phase3_chassis/cadpilot/noah-3b3-modport-camera.json").read_text(encoding="utf-8")
    assert "+30" in r3b3 and "+52" in r3b3 and "+270" in r3b3


def test_fusion_scripts_use_cm_scale_not_raw_mm() -> None:
    num_re = re.compile(r"(?:createByReal|Point3D\.create)\(([^)]+)\)")
    for _, _, path in ALL_RECIPES:
        data = json.loads(path.read_text(encoding="utf-8"))
        scripts = [data["ghostScript"]] + [s["showMeScript"] for s in data["steps"]]
        for idx, code in enumerate(scripts):
            for match in num_re.finditer(code):
                for tok in match.group(1).split(","):
                    tok = tok.strip()
                    try:
                        val = abs(float(tok))
                        assert val <= 80.0, f"{path.name} script[{idx}] suspicious large cm literal {val}"
                    except ValueError:
                        pass


def test_embedded_cadlearning_submodule_wired(monkeypatch: pytest.MonkeyPatch) -> None:
    gitmodules = REPO_ROOT / ".gitmodules"
    assert gitmodules.exists(), ".gitmodules must exist for embedded tools/cadlearning"
    gitmodules_text = gitmodules.read_text(encoding="utf-8")
    assert "tools/cadlearning" in gitmodules_text
    assert "https://github.com/srain0626/cadpilot-overlay.git" in gitmodules_text

    assert (EMBEDDED_CADLEARNING_DIR / "package.json").exists()
    assert (EMBEDDED_CADLEARNING_DIR / "scripts/push-guide.mjs").exists()

    monkeypatch.delenv("CADLEARNING_DIR", raising=False)
    assert _resolve_default_cadlearning_dir() == EMBEDDED_CADLEARNING_DIR
