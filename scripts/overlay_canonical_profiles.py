#!/usr/bin/env python3
"""Overlay canonical profiles onto an extracted stable upstream tree; fail closed."""

import argparse
import pathlib
import shutil

import yaml

PROFILES = {
    "amaze-fun-ceiling-light": "amaze_fun_ceiling_light.yaml",
    "etoo-panel-heater": "etoo_panel_heater.yaml",
}


def product_ids(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {str(p["id"]) for p in (data.get("products") or []) if "id" in p}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("upstream", type=pathlib.Path)
    parser.add_argument("canonical", type=pathlib.Path)
    args = parser.parse_args()
    target = args.upstream / "custom_components/tuya_local/devices"
    if not target.is_dir():
        raise SystemExit("Missing upstream device directory")
    existing = {}
    for path in sorted(target.glob("*.yaml")):
        for pid in product_ids(path):
            existing.setdefault(pid, set()).add(path.name)
    pending = []
    for directory, name in PROFILES.items():
        source = args.canonical / "devices" / directory / "tuya-local" / name
        ids = product_ids(source)
        if not ids:
            raise SystemExit(f"No product IDs: {source}")
        if (target / name).exists():
            raise SystemExit(f"Upstream filename collision: {name}")
        for pid in ids:
            if pid in existing:
                raise SystemExit(f"Product ID collision: {pid}: {existing[pid]}")
            existing[pid] = {name}
        pending.append((source, target / name))
    for source, destination in pending:
        shutil.copyfile(source, destination)
        print(f"Added {destination.name}")


if __name__ == "__main__":
    main()
