"""Refresh a compact, allowlisted subset of Loyalsoldier's direct rules."""
import argparse
import re
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "direct.sgmodule"
URL = "https://raw.githubusercontent.com/Loyalsoldier/surge-rules/release/ruleset/direct.txt"
BEGIN = "# BEGIN MANAGED LOYALSOLDIER DIRECT"
END = "# END MANAGED LOYALSOLDIER DIRECT"
ANCHOR = "# No catch-all rules"
# Deliberately do not allow global/cloud-hosting/AI/Apple/Google domains.
ALLOW = set("""
qq.com qpic.cn qlogo.cn tencent.com gtimg.com gtimg.cn
baidu.com bdimg.com bdstatic.com bdurl.net baidupcs.com
taobao.com taobaocdn.com tmall.com alipay.com alipayobjects.com
alicdn.com cainiao.com jd.com jdcdn.com 360buyimg.com 360buy.com
163.com 126.com 127.net 126.net 163yun.com music.163.com
bilibili.com bilivideo.com bilivideo.cn hdslb.com biliapi.com biliapi.net
biligame.com biligame.net
douyin.com douyincdn.com douyinpic.com douyinstatic.com amemv.com
byteimg.com bytedance.com bytemastatic.com bytemaimg.com ecombdimg.com
kuaishou.com gifshow.com kwai.net
weibo.com weibo.cn sinaimg.cn sina.com.cn sina.cn
meituan.com dianping.com meituan.net
xiaohongshu.com xhscdn.com xhslink.com
zhihu.com zhimg.com
iqiyi.com qiyi.com qiyipic.com youku.com tudou.com
ctrip.com qunar.com 12306.cn
pinduoduo.com yangkeduo.com
mi.com miui.com
chaoxing.com aichaoxing.com xuexitong.com zztfly.com
xiaoheihe.cn hypergryph.com brawlstars.cn qishui.com
10010.com 189.cn 10086.cn
umeng.com tingyun.com shouqianba.com
""".split())
# Keep the default module small; any unexpected expansion fails closed.
MAX_RULES = 512
MAX_BYTES = 8 * 1024 * 1024
HOST = re.compile(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+")
RULE = re.compile(r"(DOMAIN|DOMAIN-SUFFIX),([a-z0-9.-]+)", re.I)


def parents(host):
    labels = host.split(".")
    return (".".join(labels[i:]) for i in range(len(labels)))


def personal_only(source):
    if source.count(BEGIN) != source.count(END) or source.count(BEGIN) > 1:
        raise ValueError("Invalid managed section markers")
    if BEGIN in source:
        a, b = source.index(BEGIN), source.index(END)
        if b < a:
            raise ValueError("Reversed managed section markers")
        source = source[:a] + source[b + len(END):].lstrip("\r\n")
    if source.count(ANCHOR) != 1:
        raise ValueError("Missing or duplicate insertion anchor")
    return source


def select(upstream, personal, minimum=10000):
    candidates = set()
    valid = 0
    for raw in upstream.splitlines():
        m = RULE.fullmatch(raw.strip())
        if not m:
            continue
        kind, host = m.group(1).upper(), m.group(2).lower()
        if not HOST.fullmatch(host):
            continue
        valid += 1
        if any(root in ALLOW for root in parents(host)):
            candidates.add((kind, host))
    if valid < minimum:
        raise ValueError(f"Upstream incomplete: {valid} valid rules")
    existing = set()
    for raw in personal.splitlines():
        parts = raw.strip().split(",")
        if len(parts) == 3 and parts[2].upper() == "DIRECT":
            existing.add((parts[0].upper(), parts[1].lower()))
    suffixes = {host for kind, host in candidates | existing if kind == "DOMAIN-SUFFIX"}
    out = []
    for kind, host in sorted(candidates):
        if (kind, host) in existing:
            continue
        ancestors = list(parents(host))
        if kind == "DOMAIN-SUFFIX":
            ancestors = ancestors[1:]
        if any(parent in suffixes for parent in ancestors) or (kind == "DOMAIN" and ("DOMAIN-SUFFIX", host) in existing):
            continue
        out.append(f"{kind},{host},DIRECT")
    if not out or len(out) > MAX_RULES:
        raise ValueError(f"Unexpected selected rule count: {len(out)}")
    return out


def render(source, upstream, minimum=10000):
    personal = personal_only(source)
    rules = select(upstream, personal, minimum)
    block = BEGIN + "\n# Source: " + URL + "\n" + "\n".join(rules) + "\n" + END + "\n\n"
    return personal.replace(ANCHOR, block + ANCHOR), len(rules)


def self_test():
    original = "[Rule]\nDOMAIN-SUFFIX,chaoxing.com,DIRECT\n\n" + ANCHOR + "\n"
    sample = "\n".join([
        "DOMAIN-SUFFIX,qq.com", "DOMAIN,foo.qq.com",
        "DOMAIN-SUFFIX,chaoxing.com", "DOMAIN,api.chaoxing.com",
        "DOMAIN,bag.itunes.apple.com", "DOMAIN,gemini.google.com",
        "DOMAIN-SUFFIX,notqq.com", "DOMAIN-SUFFIX,qq.com.evil.org",
        "DOMAIN-SUFFIX,bilibili.com", "DOMAIN-SUFFIX,github.com",
    ])
    result, count = render(original, sample, minimum=1)
    assert count == 2 and "DOMAIN-SUFFIX,qq.com,DIRECT" in result
    assert "DOMAIN-SUFFIX,bilibili.com,DIRECT" in result
    assert "apple.com" not in result and "google.com" not in result
    assert "notqq.com" not in result and "evil.org" not in result
    assert "foo.qq.com" not in result and "api.chaoxing.com" not in result
    assert result.count("DOMAIN-SUFFIX,chaoxing.com,DIRECT") == 1
    assert render(result, sample, minimum=1)[0] == result
    try:
        render(original, sample)
    except ValueError:
        pass
    else:
        raise AssertionError("Incomplete upstream accepted")
    print("Self-test passed")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
        return
    with urlopen(URL, timeout=60) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Upstream exceeds size limit")
    upstream = data.decode("utf-8-sig")
    current = SOURCE.read_text(encoding="utf-8-sig")
    result, count = render(current, upstream)
    if result != current:
        SOURCE.write_text(result, encoding="utf-8")
    print(f"Selected {count} upstream rules")


if __name__ == "__main__":
    main()
