"""Generate the Mihomo classical rule list from the canonical Shadowrocket module."""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "shadowrocket" / "direct.sgmodule"
LEGACY_TARGET = ROOT / "direct.sgmodule"
TARGET = ROOT / "clash" / "direct.list"
DOMAIN = re.compile(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
HEADER = (
    "# Generated from shadowrocket/direct.sgmodule by scripts/sync_direct.py; do not edit.\n"
    "# Mihomo / Clash Verge: classical rule-provider, behavior: classical.\n\n"
)


def render(source):
    in_rules = False
    found = False
    rules = []
    seen = set()
    for number, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", ";", "//")):
            continue
        if line.startswith("[") and line.endswith("]"):
            in_rules = line.lower() == "[rule]"
            found = found or in_rules
            continue
        if not in_rules:
            continue
        parts = [part.strip() for part in line.split(",")]
        if len(parts) != 3:
            raise ValueError(f"Line {number}: unsupported rule: {line}")
        kind, host, policy = parts
        if kind.upper() not in ("DOMAIN", "DOMAIN-SUFFIX") or policy.upper() != "DIRECT" or not DOMAIN.fullmatch(host):
            raise ValueError(f"Line {number}: expected a domain DIRECT rule: {line}")
        rule = f"{kind.upper()},{host.lower()}"
        if rule not in seen:
            seen.add(rule)
            rules.append(rule)
    if not found or not rules:
        raise ValueError("Missing or empty [Rule] section; refusing to overwrite the list")
    return HEADER + "\n".join(rules) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail if generated or compatibility files differ")
    args = parser.parse_args()

    source_bytes = SOURCE.read_bytes()
    expected_list = render(source_bytes.decode("utf-8-sig")).encode("utf-8")
    expected_legacy = source_bytes
    targets = {
        TARGET: expected_list,
        LEGACY_TARGET: expected_legacy,
    }
    mismatches = [path for path, expected in targets.items()
                  if not path.exists() or path.read_bytes() != expected]

    if args.check:
        if mismatches:
            names = ", ".join(str(path.relative_to(ROOT)) for path in mismatches)
            raise SystemExit(f"Out of sync: {names}; run python3 scripts/sync_direct.py")
        print("Clash DIRECT list and legacy Shadowrocket URL are up to date")
        return

    for path, expected in targets.items():
        if not path.exists() or path.read_bytes() != expected:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected)
            print(f"Updated {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
