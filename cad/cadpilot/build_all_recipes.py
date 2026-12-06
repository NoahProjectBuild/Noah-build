"""Unified CLI to build, validate, sync, and launch all 14 Noah CadPilot recipes (ENV, 1B, 2A, 3B, 6A)."""

from __future__ import annotations

import argparse
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from cad.cadpilot.common import validate_recipe  # noqa: E402

EMBEDDED_CADLEARNING_DIR = REPO_ROOT / "tools" / "cadlearning"


def _resolve_default_cadlearning_dir() -> Path:
    env_dir = os.environ.get("CADLEARNING_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    if EMBEDDED_CADLEARNING_DIR.exists() or (REPO_ROOT / ".gitmodules").exists():
        return EMBEDDED_CADLEARNING_DIR
    for candidate in (REPO_ROOT.parent / "CadLearning", REPO_ROOT.parent / "cadpilot-overlay"):
        if candidate.exists():
            return candidate
    return EMBEDDED_CADLEARNING_DIR


DEFAULT_CADLEARNING_DIR = _resolve_default_cadlearning_dir()

TRACK_MODULES: dict[str, list[tuple[str, str, Path]]] = {
    "env": [
        (
            "env1",
            "cad.envelopes.cadpilot.recipe_env1",
            REPO_ROOT / "cad/envelopes/cadpilot/noah-env1-icd-dummies.json",
        ),
    ],
    "1b": [
        (
            "1b1",
            "",
            REPO_ROOT / "cad/phase1b_actuator/cadpilot/noah-1b1-coupon-motor.json",
        ),
        (
            "1b2",
            "",
            REPO_ROOT / "cad/phase1b_actuator/cadpilot/noah-1b2-herringbone-gears.json",
        ),
        (
            "1b3",
            "",
            REPO_ROOT / "cad/phase1b_actuator/cadpilot/noah-1b3-carrier-hub.json",
        ),
        (
            "1b4",
            "",
            REPO_ROOT / "cad/phase1b_actuator/cadpilot/noah-1b4-pcb-cover-assembly.json",
        ),
    ],
    "2a": [
        (
            "2a1",
            "cad.phase2_leg_jig.cadpilot.modules.recipe_2a1",
            REPO_ROOT / "cad/phase2_leg_jig/cadpilot/noah-2a1-hip-and-links.json",
        ),
        (
            "2a2",
            "cad.phase2_leg_jig.cadpilot.modules.recipe_2a2",
            REPO_ROOT / "cad/phase2_leg_jig/cadpilot/noah-2a2-knee-belt-stops.json",
        ),
        (
            "2a3",
            "cad.phase2_leg_jig.cadpilot.modules.recipe_2a3",
            REPO_ROOT / "cad/phase2_leg_jig/cadpilot/noah-2a3-vertical-jig.json",
        ),
    ],
    "3b": [
        (
            "3b1",
            "cad.phase3_chassis.cadpilot.modules.recipe_3b1",
            REPO_ROOT / "cad/phase3_chassis/cadpilot/noah-3b1-chassis-bulkheads.json",
        ),
        (
            "3b2",
            "cad.phase3_chassis.cadpilot.modules.recipe_3b2",
            REPO_ROOT / "cad/phase3_chassis/cadpilot/noah-3b2-battery-avionics.json",
        ),
        (
            "3b3",
            "cad.phase3_chassis.cadpilot.modules.recipe_3b3",
            REPO_ROOT / "cad/phase3_chassis/cadpilot/noah-3b3-modport-camera.json",
        ),
    ],
    "6a": [
        (
            "6a1",
            "cad.modules.cadpilot.modules.recipe_6a1",
            REPO_ROOT / "cad/modules/cadpilot/noah-6a1-arm-5dof-cad.json",
        ),
        (
            "6a2",
            "cad.modules.cadpilot.modules.recipe_6a2",
            REPO_ROOT / "cad/modules/cadpilot/noah-6a2-local-buck-base.json",
        ),
        (
            "6a3",
            "cad.modules.cadpilot.modules.recipe_6a3",
            REPO_ROOT / "cad/modules/cadpilot/noah-6a3-so101-adapter-jig.json",
        ),
    ],
}


def _all_module_ids() -> dict[str, tuple[str, Path]]:
    out: dict[str, tuple[str, Path]] = {}
    for track, items in TRACK_MODULES.items():
        for mid, _mod, path in items:
            out[mid] = (track, path)
    return out


def build_track(track: str) -> list[Path]:
    if track == "1b":
        script = REPO_ROOT / "cad/phase1b_actuator/cadpilot/build_cadpilot_recipes.py"
        res = subprocess.run([sys.executable, str(script), "--module", "all"], check=True)
        if res.returncode != 0:
            raise RuntimeError("Phase 1B recipe build failed")
        paths: list[Path] = []
        for _mid, _mod, path in TRACK_MODULES["1b"]:
            data = json.loads(path.read_text(encoding="utf-8"))
            validate_recipe(data)
            paths.append(path)
        return paths

    built: list[Path] = []
    for _mid, mod_name, out_path in TRACK_MODULES[track]:
        mod = importlib.import_module(mod_name)
        mod = importlib.reload(mod)
        recipe = mod.build_recipe()
        validate_recipe(recipe)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(recipe, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        max_ak = max(len(s["actionKorean"]) for s in recipe["steps"])
        print(f"[OK] {out_path.name}: {len(recipe['steps'])} steps, max actionKorean={max_ak} chars")
        built.append(out_path)
    return built


def _npm_executable() -> str:
    npm_cmd = shutil.which("npm.cmd" if sys.platform == "win32" else "npm") or shutil.which("npm")
    if not npm_cmd:
        raise RuntimeError("npm executable not found. Please install Node.js 20+ (https://nodejs.org/).")
    return npm_cmd


def ensure_cadlearning_ready(
    cadlearning_dir: Path,
    *,
    build_app: bool = False,
    install_addin: bool = False,
) -> None:
    cadlearning_dir = cadlearning_dir.resolve()
    if cadlearning_dir == EMBEDDED_CADLEARNING_DIR.resolve() and not (cadlearning_dir / "package.json").exists():
        print("[SETUP] Initializing built-in submodule tools/cadlearning...")
        try:
            subprocess.run(
                ["git", "submodule", "update", "--init", "--recursive", "tools/cadlearning"],
                cwd=str(REPO_ROOT),
                check=True,
            )
        except subprocess.CalledProcessError:
            if sys.platform == "win32":
                subprocess.run(
                    [
                        "git",
                        "-c",
                        "http.sslBackend=openssl",
                        "submodule",
                        "update",
                        "--init",
                        "--recursive",
                        "tools/cadlearning",
                    ],
                    cwd=str(REPO_ROOT),
                    check=True,
                )
            else:
                raise

    if build_app:
        electron_bin = cadlearning_dir / (
            "node_modules/electron/dist/electron.exe" if sys.platform == "win32" else "node_modules/.bin/electron"
        )
        built_main = cadlearning_dir / "out/main/index.js"

        if not electron_bin.exists():
            print("[SETUP] Installing CadLearning dependencies...")
            npm_cmd = _npm_executable()
            install_args = (
                [npm_cmd, "ci"] if (cadlearning_dir / "package-lock.json").exists() else [npm_cmd, "install"]
            )
            subprocess.run(install_args, cwd=str(cadlearning_dir), check=True)

        if not built_main.exists():
            print("[SETUP] Building CadLearning overlay bundle (npm run build)...")
            npm_cmd = _npm_executable()
            subprocess.run([npm_cmd, "run", "build"], cwd=str(cadlearning_dir), check=True)

    if install_addin:
        addin_script = cadlearning_dir / "scripts/install-fusion-addin.ps1"
        if sys.platform == "win32":
            if not addin_script.exists():
                raise FileNotFoundError(f"Fusion Add-In installer not found: {addin_script}")
            subprocess.run(
                ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(addin_script)],
                cwd=str(cadlearning_dir),
                check=True,
            )
        else:
            print("[INFO] Skipping Fusion 360 Add-In auto-install (Windows-only script).")


def sync_to_cadlearning(paths: list[Path], cadlearning_dir: Path) -> None:
    ensure_cadlearning_ready(cadlearning_dir, build_app=False)
    guides_dir = cadlearning_dir / "guides"
    if not guides_dir.exists():
        raise FileNotFoundError(f"CadLearning guides directory not found: {guides_dir}")
    for path in paths:
        dest = guides_dir / path.name
        shutil.copy2(path, dest)
    print(f"[SYNC] Copied {len(paths)} recipe JSONs to {guides_dir}")


def launch_module(module_id: str, cadlearning_dir: Path) -> None:
    id_map = _all_module_ids()
    if module_id not in id_map:
        raise ValueError(f"Unknown module '{module_id}'. Available: {', '.join(sorted(id_map))}")
    ensure_cadlearning_ready(cadlearning_dir, build_app=True)
    track, target_path = id_map[module_id]
    push_script = cadlearning_dir / "scripts/push-guide.mjs"
    if not push_script.exists():
        raise FileNotFoundError(f"push-guide.mjs not found: {push_script}")

    siblings = [p for _m, _mod, p in TRACK_MODULES[track] if p != target_path]
    order = siblings + [target_path]
    for path in order:
        print(f"[LAUNCH] Pushing {path.name} -> CadPilot Overlay...")
        subprocess.run(["node", str(push_script), str(path)], cwd=str(cadlearning_dir), check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build, validate, sync, and launch Noah CadPilot recipes.")
    parser.add_argument(
        "--track",
        choices=["all", "env", "1b", "2a", "3b", "6a"],
        default="all",
        help="Target track to build and validate.",
    )
    parser.add_argument(
        "--sync-cadlearning",
        action="store_true",
        help="Copy built JSON recipes into CadLearning/guides/.",
    )
    parser.add_argument(
        "--cadlearning-dir",
        type=Path,
        default=DEFAULT_CADLEARNING_DIR,
        help="Path to local CadLearning checkout.",
    )
    parser.add_argument(
        "--launch",
        type=str,
        default="",
        help="Module ID to launch in CadPilot Overlay (e.g. env1, 1b1, 2a1, 3b1, 6a1).",
    )
    parser.add_argument(
        "--setup",
        action="store_true",
        help="Initialize built-in tools/cadlearning submodule, install npm packages, and build the Electron overlay bundle.",
    )
    parser.add_argument(
        "--install-addin",
        action="store_true",
        help="Install the CadPilotBridge Fusion 360 Add-In (Windows).",
    )
    args = parser.parse_args()

    tracks = list(TRACK_MODULES.keys()) if args.track == "all" else [args.track]
    all_built: list[Path] = []
    for t in tracks:
        all_built.extend(build_track(t))

    total_steps = sum(len(json.loads(p.read_text(encoding="utf-8"))["steps"]) for p in all_built)
    print(f"ALL {len(all_built)} RECIPES VALIDATED OK ({total_steps} steps total)")

    if args.setup or args.install_addin:
        ensure_cadlearning_ready(args.cadlearning_dir, build_app=args.setup, install_addin=args.install_addin)

    if args.sync_cadlearning:
        sync_to_cadlearning(all_built, args.cadlearning_dir)

    if args.launch:
        launch_module(args.launch, args.cadlearning_dir)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
