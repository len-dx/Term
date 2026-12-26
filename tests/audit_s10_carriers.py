#!/usr/bin/env python3
"""Verify the S10 carrier files and their inclusion in a packaged IPA."""

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path


EXPECTED_CARRIERS = {
    "read_s10_template.hwx": (
        65536,
        "de8938698eaa106637d8082fb6c2e120b5ebad855eec26caf56160d721c0eb7c",
    ),
    "zero_s10_template.hwx": (
        65536,
        "28d98dcf58375515988aa6e2bc721af5a4713a29507e1abfa4ad4bdb532ad2fd",
    ),
}


def _check_data(name: str, data: bytes) -> list[str]:
    expected_size, expected_digest = EXPECTED_CARRIERS[name]
    issues = []
    if len(data) != expected_size:
        issues.append(
            f"{name}: size {len(data)} bytes; expected {expected_size} bytes"
        )
    digest = hashlib.sha256(data).hexdigest()
    if digest != expected_digest:
        issues.append(f"{name}: SHA-256 {digest}; expected {expected_digest}")
    return issues


def audit_resources(resources_dir: Path) -> list[str]:
    issues = []
    for name in EXPECTED_CARRIERS:
        path = resources_dir / name
        try:
            data = path.read_bytes()
        except OSError as exc:
            issues.append(f"{name}: cannot read {path}: {exc}")
            continue
        issues.extend(_check_data(name, data))
    return issues


def audit_ipa(ipa_path: Path) -> list[str]:
    issues = []
    try:
        with zipfile.ZipFile(ipa_path) as archive:
            names_by_basename: dict[str, list[str]] = {
                name: [] for name in EXPECTED_CARRIERS
            }
            for entry in archive.namelist():
                basename = entry.rsplit("/", 1)[-1]
                if basename in names_by_basename:
                    names_by_basename[basename].append(entry)

            for name, entries in names_by_basename.items():
                if not entries:
                    issues.append(f"{name}: missing from IPA {ipa_path}")
                    continue
                expected_entry = f"Payload/Terminus.app/{name}"
                if expected_entry not in entries:
                    issues.append(
                        f"{name}: not present in the app bundle at {expected_entry}; "
                        f"found: {', '.join(entries)}"
                    )
                    continue
                if len(entries) != 1:
                    issues.append(
                        f"{name}: duplicate IPA entries: {', '.join(entries)}"
                    )
                    continue
                try:
                    data = archive.read(entries[0])
                except (KeyError, OSError, RuntimeError, zipfile.BadZipFile) as exc:
                    issues.append(f"{name}: cannot read IPA entry {entries[0]}: {exc}")
                    continue
                issues.extend(_check_data(name, data))
    except (OSError, zipfile.BadZipFile) as exc:
        issues.append(f"cannot open IPA {ipa_path}: {exc}")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--resources", required=True, type=Path)
    parser.add_argument("--ipa", type=Path)
    args = parser.parse_args(argv)

    issues = audit_resources(args.resources)
    if args.ipa is not None:
        issues.extend(audit_ipa(args.ipa))

    if issues:
        for issue in issues:
            print(f"FAIL: {issue}", file=sys.stderr)
        return 1
    print("S10 carrier audit PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
