"""Thin CLI to build and validate modular Noah Phase 1B CadPilot recipes."""

from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.common import validate_recipe  # noqa: E402

MODULES = {
    "1b1": ("modules.recipe_1b1", "noah-1b1-coupon-motor.json"),
    "1b2": ("modules.recipe_1b2", "noah-1b2-herringbone-gears.json"),
    "1b3": ("modules.recipe_1b3", "noah-1b3-carrier-hub.json"),
    "1b4": ("modules.recipe_1b4", "noah-1b4-pcb-cover-assembly.json"),
}


def build_one(key: str) -> Path:
    mod_name, out_name = MODULES[key]
    mod = importlib.import_module(mod_name)
    mod = importlib.reload(mod)
    recipe = mod.build_recipe()
    validate_recipe(recipe)
    out_path = ROOT / out_name
    out_path.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    max_ak = max(len(s["actionKorean"]) for s in recipe["steps"])
    print(f"[OK] {out_name}: {len(recipe['steps'])} steps, max actionKorean={max_ak} chars")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Noah Phase 1B CadPilot JSON recipes.")
    parser.add_argument(
        "--module",
        choices=["1b1", "1b2", "1b3", "1b4", "all"],
        default="all",
        help="Target module to build and validate.",
    )
    args = parser.parse_args()
    targets = list(MODULES.keys()) if args.module == "all" else [args.module]
    for key in targets:
        build_one(key)
    if args.module == "all":
        print("ALL 4 RECIPES VALIDATED OK (32 steps total)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
