#!/usr/bin/env python3
"""bench.py - Rob Run FPS Booster profile reporter.

Reads profiles.json, measures the current Windows state, prints a drift
table, and applies the values that map to a real registry write.

    python bench.py --report
    python bench.py --profile low-end --report
    python bench.py --profile max --apply
    python bench.py --restore

Exit codes: 0 = no drift (or applied cleanly), 1 = drift found, 2 = bad input.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys
from pathlib import Path

try:
    import winreg
except ImportError:  # pragma: no cover - non-Windows host
    sys.exit("bench.py targets Windows only: winreg is unavailable.")

SCHEMA = 2
HERE = Path(__file__).resolve().parent
PROFILES_PATH = HERE / "profiles.json"
LOCALAPPDATA = Path(os.environ.get("LOCALAPPDATA", str(HERE)))
BACKUP_DIR = LOCALAPPDATA / "FpsBooster"
BACKUP_PATH = BACKUP_DIR / "backup.json"

GRAPHICS_KEY = r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers"
VISUAL_FX_SUBKEY = r"Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects"
VISUAL_FX_VALUE = "VisualFXSetting"

HAGS_ON = 2
HAGS_OFF = 1
VISUAL_FX_CODES = {"let windows choose": 0, "best appearance": 1, "best performance": 2}
VISUAL_FX_LABELS = {0: "let windows choose", 1: "best appearance", 2: "best performance"}

PRIORITY_CLASSES = {
    0x40: "idle",
    0x4000: "below-normal",
    0x20: "normal",
    0x8000: "above-normal",
    0x80: "high",
    0x100: "realtime",
}

CACHE_DIRS = (
    LOCALAPPDATA / "D3DSCache",
    LOCALAPPDATA / "AMD" / "DxCache",
    LOCALAPPDATA / "NVIDIA" / "DXCache",
)
SHADER_WALK_LIMIT = 200_000

OK, CHANGE, MANUAL, NA = "ok", "change", "manual", "n/a"
MISSING = -1  # value not present; distinct from "could not read" (None)


# ---------------------------------------------------------------- profiles ---
def load_profiles(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"profiles.json not found: {path}")
    try:
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"profiles.json is not valid JSON: {exc}") from exc

    if data.get("schema") != SCHEMA:
        raise SystemExit(f"unsupported schema {data.get('schema')!r}, expected {SCHEMA}")

    profiles = data.get("profiles")
    if not isinstance(profiles, dict) or not profiles:
        raise SystemExit("profiles section missing or empty")
    return data


def pick_profile(data: dict, name: str | None) -> tuple[str, dict]:
    profiles = data["profiles"]
    key = name or data.get("default_profile") or next(iter(profiles))
    if key not in profiles:
        raise SystemExit(f"unknown profile {key!r}; available: {', '.join(profiles)}")
    return key, profiles[key]


# ------------------------------------------------------------------ probes ---
def read_dword(root: int, subkey: str, value: str) -> int | None:
    try:
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_READ) as key:
            data, _kind = winreg.QueryValueEx(key, value)
    except FileNotFoundError:
        return MISSING
    except OSError:
        return None
    return int(data) if isinstance(data, int) else None


def measure_hags() -> int | None:
    mode = read_dword(winreg.HKEY_LOCAL_MACHINE, GRAPHICS_KEY, "HwSchMode")
    if mode is None or mode == MISSING:
        return None
    return 1 if mode == HAGS_ON else 0


def measure_visual_fx() -> int | None:
    return read_dword(winreg.HKEY_CURRENT_USER, VISUAL_FX_SUBKEY, VISUAL_FX_VALUE)


def measure_shader_cache_mb() -> int:
    total = 0
    seen = 0
    for root in CACHE_DIRS:
        if not root.is_dir():
            continue
        for dirpath, _dirnames, filenames in os.walk(root):
            for name in filenames:
                seen += 1
                if seen > SHADER_WALK_LIMIT:
                    return total // (1024 * 1024)
                try:
                    total += (Path(dirpath) / name).stat().st_size
                except OSError:
                    continue
    return total // (1024 * 1024)


def measure_priority() -> str:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.GetPriorityClass.argtypes = [ctypes.c_void_p]
    kernel32.GetPriorityClass.restype = ctypes.c_uint32
    value = kernel32.GetPriorityClass(kernel32.GetCurrentProcess())
    return PRIORITY_CLASSES.get(value, f"unknown(0x{value:x})")


# ------------------------------------------------------------------- table ---
def build_rows(profile: dict) -> list[dict]:
    rows: list[dict] = []

    want_hags = bool(profile.get("gpu_scheduling"))
    have_hags = measure_hags()
    rows.append(
        {
            "name": "GPU scheduling",
            "current": "unknown" if have_hags is None else ("on" if have_hags else "off"),
            "target": "on" if want_hags else "off",
            "status": NA if have_hags is None else (OK if bool(have_hags) == want_hags else CHANGE),
            "writable": have_hags is not None,
        }
    )

    want_fx = VISUAL_FX_CODES.get(str(profile.get("visual_effects", "")).lower())
    have_fx = measure_visual_fx()
    # An absent value means Windows' default, which is "let windows choose" (0).
    effective_fx = 0 if have_fx == MISSING else have_fx
    if want_fx is None:
        fx_status = MANUAL
    elif effective_fx is None:
        fx_status = NA
    else:
        fx_status = OK if effective_fx == want_fx else CHANGE
    rows.append(
        {
            "name": "Visual effects",
            "current": (
                "unknown"
                if effective_fx is None
                else VISUAL_FX_LABELS.get(effective_fx, f"custom({effective_fx})")
            ),
            "target": (
                str(profile.get("visual_effects"))
                if want_fx is not None
                else "unchanged"
            ),
            "status": fx_status,
            "writable": want_fx is not None and effective_fx is not None,
        }
    )

    cache_now = measure_shader_cache_mb()
    cache_want = int(profile.get("shader_cache_mb") or 0)
    rows.append(
        {
            "name": "Shader cache",
            "current": f"{cache_now} MB",
            "target": f"~{cache_want} MB",
            "status": OK if cache_now <= cache_want else MANUAL,
            "writable": False,
        }
    )

    rows.append(
        {
            "name": "Frame pacing",
            "current": "game-side",
            "target": "game-side",
            "status": MANUAL,
            "writable": False,
        }
    )

    rows.append(
        {
            "name": "Process priority",
            "current": measure_priority(),
            "target": str(profile.get("priority", "normal")),
            "status": MANUAL,
            "writable": False,
        }
    )

    return rows


def print_table(rows: list[dict], profile_name: str) -> None:
    head = ("PARAMETER", "CURRENT", "TARGET", "STATUS")
    widths = [
        max(len(head[0]), *(len(r["name"]) for r in rows)),
        max(len(head[1]), *(len(r["current"]) for r in rows)),
        max(len(head[2]), *(len(r["target"]) for r in rows)),
        len(head[3]),
    ]

    def line(cells: tuple[str, ...]) -> str:
        return "  ".join(cell.ljust(width) for cell, width in zip(cells, widths))

    print(f"profile: {profile_name}")
    print(line(head))
    print("-" * (sum(widths) + 6))
    for row in rows:
        print(line((row["name"], row["current"], row["target"], row["status"])))


# ------------------------------------------------------------------- apply ---
def snapshot() -> dict:
    hags = read_dword(winreg.HKEY_LOCAL_MACHINE, GRAPHICS_KEY, "HwSchMode")
    fx = measure_visual_fx()
    return {
        "hw_sch_mode": None if hags in (None, MISSING) else hags,
        "hw_sch_mode_present": hags not in (None, MISSING),
        "visual_fx": None if fx in (None, MISSING) else fx,
        "visual_fx_present": fx not in (None, MISSING),
    }


def write_dword(root: int, subkey: str, value: str, data: int) -> None:
    with winreg.CreateKeyEx(root, subkey, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, value, 0, winreg.REG_DWORD, data)


def save_backup() -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_PATH.write_text(json.dumps(snapshot(), indent=2), encoding="utf-8")
    return BACKUP_PATH


def apply_rows(rows: list[dict], profile: dict, dry_run: bool) -> int:
    pending = [r for r in rows if r["status"] == CHANGE and r["writable"]]
    if not pending:
        print("nothing to apply: every writable parameter already matches")
        return 0

    if dry_run:
        for row in pending:
            print(f"would set {row['name']}: {row['current']} -> {row['target']}")
        return 1

    backup = save_backup()
    print(f"backup written: {backup}")

    failures = 0
    for row in pending:
        try:
            if row["name"] == "GPU scheduling":
                write_dword(
                    winreg.HKEY_LOCAL_MACHINE,
                    GRAPHICS_KEY,
                    "HwSchMode",
                    HAGS_ON if profile.get("gpu_scheduling") else HAGS_OFF,
                )
            elif row["name"] == "Visual effects":
                code = VISUAL_FX_CODES[str(profile["visual_effects"]).lower()]
                write_dword(winreg.HKEY_CURRENT_USER, VISUAL_FX_SUBKEY, VISUAL_FX_VALUE, code)
            print(f"set {row['name']}: {row['current']} -> {row['target']}")
        except PermissionError:
            print(f"FAILED {row['name']}: administrator rights required")
            failures += 1
        except OSError as exc:
            print(f"FAILED {row['name']}: {exc}")
            failures += 1

    if failures:
        print("re-run from an elevated prompt to finish the remaining rows")
        return 1
    print("done: restart the game for the changes to take effect")
    return 0


def restore_value(root: int, subkey: str, value: str, saved: dict, field: str) -> None:
    """Put a value back exactly as it was: rewrite it, or delete it if absent."""
    present_key = f"{field}_present"
    before = saved.get(field)
    was_present = saved.get(present_key, before is not None)

    if was_present and before is not None:
        try:
            write_dword(root, subkey, value, int(before))
            print(f"restored {value} -> {before}")
        except OSError as exc:
            print(f"FAILED restoring {value}: {exc}")
        return

    try:
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, value)
        print(f"removed {value} (absent before apply)")
    except FileNotFoundError:
        print(f"{value} already absent")
    except OSError as exc:
        print(f"FAILED removing {value}: {exc}")


def restore() -> int:
    if not BACKUP_PATH.is_file():
        print(f"no backup at {BACKUP_PATH}; nothing to restore")
        return 2
    saved = json.loads(BACKUP_PATH.read_text(encoding="utf-8"))

    restore_value(winreg.HKEY_LOCAL_MACHINE, GRAPHICS_KEY, "HwSchMode", saved, "hw_sch_mode")
    restore_value(winreg.HKEY_CURRENT_USER, VISUAL_FX_SUBKEY, VISUAL_FX_VALUE, saved, "visual_fx")

    try:
        BACKUP_PATH.unlink()
        print(f"backup cleared: {BACKUP_PATH}")
    except OSError:
        pass

    print("restore complete: restart the game")
    return 0


# -------------------------------------------------------------------- main ---
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Report and apply Rob Run FPS Booster profiles.",
        epilog="Writes need an elevated prompt for GPU scheduling (HKLM).",
    )
    parser.add_argument("--profile", help="profile key from profiles.json")
    parser.add_argument("--profiles", type=Path, default=PROFILES_PATH, help="path to profiles.json")
    parser.add_argument("--report", action="store_true", help="print the drift table (default action)")
    parser.add_argument("--apply", action="store_true", help="write the parameters that differ")
    parser.add_argument("--restore", action="store_true", help="revert the last --apply")
    parser.add_argument("--dry-run", action="store_true", help="show what --apply would change")
    parser.add_argument("--quiet", action="store_true", help="only print the verdict line")
    args = parser.parse_args(argv)

    if args.restore:
        return restore()

    data = load_profiles(args.profiles)
    profile_name, profile = pick_profile(data, args.profile)
    rows = build_rows(profile)

    if not args.quiet:
        print_table(rows, profile_name)

    drift = [r for r in rows if r["status"] == CHANGE]
    measurable = [r for r in rows if r["status"] in (OK, CHANGE)]
    if not measurable:
        print(f"no measurable parameters on this system; profile '{profile_name}' is advisory only")
        return 0
    if not drift:
        print(f"all measurable parameters match profile '{profile_name}'")
        return 0

    print(f"{len(drift)} parameter(s) differ from profile '{profile_name}'")
    if args.apply or args.dry_run:
        return apply_rows(rows, profile, args.dry_run)
    return 1


if __name__ == "__main__":
    sys.exit(main())
