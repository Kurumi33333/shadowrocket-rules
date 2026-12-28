"""Generate the Shadowrocket ISP module using MetaCubeX domain lists."""
import re
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite"
CUSTOM_SOURCE = ROOT / "clash" / "isp-custom.list"
POLICY = "ISP"
TARGET = ROOT / "shadowrocket" / "ai-isp.sgmodule"
LEGACY_TARGET = ROOT / "ai-isp.sgmodule"
LICENSE_SOURCE = ROOT / "shadowrocket" / "ai-isp.LICENSE"
LEGACY_LICENSE = ROOT / "ai-isp.LICENSE"

SERVICES = (
    ("openai", "OpenAI / Codex", "chatgpt.com"),
    ("google-gemini", "Google AI", "gemini.google.com"),
    ("meta", "Meta / Muse", "muse.ai"),
    ("anthropic", "Anthropic / Claude", "claude.ai"),
)
DOMAIN = re.compile(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


def load_rules(name, required_domain):
    with urlopen(f"{UPSTREAM}/{name}.list", timeout=30) as response:
        lines = response.read().decode("utf-8-sig").splitlines()
    rules = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        suffix = line.startswith("+.")
        domain = line[2:] if suffix else line
        if not DOMAIN.fullmatch(domain):
            raise ValueError(f"{name}: unsupported domain rule {line!r}")
        kind = "DOMAIN-SUFFIX" if suffix else "DOMAIN"
        rules.append((kind, domain))
    if not any(
        required_domain == domain
        or (kind == "DOMAIN-SUFFIX" and required_domain.endswith("." + domain))
        for kind, domain in rules
    ):
        raise ValueError(f"{name}: expected domain {required_domain} is missing")
    return rules


def write_if_changed(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != content:
        path.write_bytes(content)
        print(f"Updated {path.relative_to(ROOT)}")


def main():
    output = [
        "#!name=AI 走 ISP",
        f"#!desc=OpenAI、Google AI、Meta 和 Anthropic 走 {POLICY}",
        "",
        "# Source: https://github.com/MetaCubeX/meta-rules-dat",
        "# Converted to Shadowrocket format. See ai-isp.LICENSE.",
        "[Rule]",
    ]

    custom_domains = CUSTOM_SOURCE.read_text(encoding="utf-8-sig").splitlines()
    output.extend(("", "# Custom ISP domains"))
    for raw in custom_domains:
        domain = raw.strip()
        if not domain or domain.startswith("#"):
            continue
        if domain.startswith("+."):
            host = domain[2:]
            if not DOMAIN.fullmatch(host):
                raise ValueError(f"Unsupported custom domain rule: {domain!r}")
            output.append(f"DOMAIN-SUFFIX,{host},{POLICY}")
        else:
            if not DOMAIN.fullmatch(domain):
                raise ValueError(f"Unsupported custom domain rule: {domain!r}")
            output.append(f"DOMAIN,{domain},{POLICY}")

    for name, title, domain in SERVICES:
        output.extend(("", f"# {title}"))
        output.extend(f"{kind},{host},{POLICY}" for kind, host in load_rules(name, domain))

    generated = ("\n".join(output) + "\n").encode("utf-8")
    license_bytes = LICENSE_SOURCE.read_bytes()
    write_if_changed(TARGET, generated)
    write_if_changed(LEGACY_TARGET, generated)
    write_if_changed(LEGACY_LICENSE, license_bytes)


if __name__ == "__main__":
    main()
