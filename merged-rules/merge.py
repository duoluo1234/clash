#!/usr/bin/env python3
"""Hourly merger: Aethersailor Custom_* lists -> WispBoo custom rulesets.
Outputs custom-direct.txt / custom-proxy.txt (sing-geosite text format:
domain:=suffix, full:=exact, keyword:). Direct product is diffed against
MetaCubeX geosite cn only, so entries merged upstream into cn drop out
automatically while every other client works out of the box without
needing extra GEOSITE direct rules. On any fetch/parse failure the
previous product is kept.
"""
import json, os, sys, time, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
WWW = os.environ.get("OUT_DIR") or os.path.join(BASE, "www")
LOG = os.path.join(BASE, "merge.log")
AETH = "https://raw.githubusercontent.com/Aethersailor/Custom_OpenClash_Rules/main/rule/"
META = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/"
DIRECT_COVER = ["cn"]

def log(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line)
    with open(LOG, "a") as f: f.write(line + "\n")

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "rules-merger/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")

def parse_classical(text):
    """Aethersailor .list -> (full, suffix, keyword, dropped_counts)"""
    full, suffix, keyword, dropped, ips = [], [], [], {}, []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"): continue
        parts = line.split(",")
        t = parts[0].upper()
        if t == "DOMAIN" and len(parts) > 1: full.append(parts[1].lower())
        elif t == "DOMAIN-SUFFIX" and len(parts) > 1: suffix.append(parts[1].lower())
        elif t == "DOMAIN-KEYWORD" and len(parts) > 1: keyword.append(parts[1].lower())
        elif t in ("IP-CIDR", "IP-CIDR6") and len(parts) > 1: ips.append(parts[1])
        else: dropped[t] = dropped.get(t, 0) + 1
    return full, suffix, keyword, dropped, ips

def parse_meta(text):
    full, suffix = set(), set()
    for line in text.splitlines():
        line = line.strip().lower()
        if not line or line.startswith("#"): continue
        if line.startswith("full:"): full.add(line[5:])
        elif line.startswith("domain:"): suffix.add(line[7:])
        elif line.startswith("+."): suffix.add(line[2:])
        elif ":" not in line: full.add(line)
    return full, suffix

def covered(host, full, suffix):
    if host in full: return True
    parts = host.split(".")
    return any(".".join(parts[i:]) in suffix for i in range(len(parts) - 1))

def dedupe(seq):
    """Sorted unique list: deterministic output regardless of upstream order."""
    return sorted(set(seq))

def yq(value):
    """Single-quote a YAML scalar, escaping embedded single quotes."""
    return "'" + value.replace("'", "''") + "'"

def write_product(name, lines, min_count):
    path = os.path.join(WWW, name)
    if len(lines) < min_count:
        log(f"WARN {name}: only {len(lines)} entries (<{min_count}), keeping previous product")
        return False
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(f"# rules-merger, {len(lines)} entries\n")
        f.write("\n".join(lines) + "\n")
    os.replace(tmp, path)
    log(f"OK {name}: {len(lines)} entries")
    return True

def write_text(name, text):
    path = os.path.join(WWW, name); tmp = path + ".tmp"
    with open(tmp, "w") as f: f.write(text)
    os.replace(tmp, path)

def emit_formats(prefix, full, suffix, keyword, ips):
    """mihomo yaml/list + sing-box json variants for one product."""
    full, suffix, keyword, ips = dedupe(full), dedupe(suffix), dedupe(keyword), dedupe(ips)
    classical = ([f"DOMAIN,{h}" for h in full] + [f"DOMAIN-SUFFIX,{h}" for h in suffix]
                 + [f"DOMAIN-KEYWORD,{k}" for k in keyword]
                 + [f"{'IP-CIDR6' if ':' in ip else 'IP-CIDR'},{ip},no-resolve" for ip in ips])
    write_text(f"{prefix}.list", "\n".join(classical) + "\n")
    write_text(f"{prefix}-classical.yaml",
               "payload:\n" + "".join(f"  - {yq(c)}\n" for c in classical))
    write_text(f"{prefix}.yaml", "payload:\n"
               + "".join(f"  - {yq(h)}\n" for h in full)
               + "".join(f"  - {yq('+.' + h)}\n" for h in suffix))
    write_text(f"{prefix}-ip.yaml", "payload:\n" + "".join(f"  - {yq(ip)}\n" for ip in ips))
    rule = {}
    if full: rule["domain"] = full
    if suffix: rule["domain_suffix"] = suffix
    if keyword: rule["domain_keyword"] = keyword
    write_text(f"{prefix}.json", json.dumps({"version": 3, "rules": [rule]}, indent=1) + "\n")
    write_text(f"{prefix}-ip.json", json.dumps(
        {"version": 3, "rules": [{"ip_cidr": ips}] if ips else []}, indent=1) + "\n")
    log(f"{prefix}: full={len(full)} suffix={len(suffix)} keyword={len(keyword)} ip={len(ips)}")


def main():
    os.makedirs(WWW, exist_ok=True)
    try:
        d_full, d_suf, d_kw, d_drop, d_ip = parse_classical(fetch(AETH + "Custom_Direct.list"))
        p_full, p_suf, p_kw, p_drop, p_ip = parse_classical(fetch(AETH + "Custom_Proxy.list"))
        s_full, s_suf, s_kw, s_drop, s_ip = parse_classical(fetch(AETH + "Steam_CDN.list"))
    except Exception as e:
        log(f"FAIL fetch Aethersailor lists: {e}; keeping previous products")
        return 1
    # Steam CDN domains join direct; its IP-CIDRs cannot go in a domain ruleset
    d_full += s_full; d_suf += s_suf; d_kw += s_kw; d_ip += s_ip
    # conflict: host in both direct and proxy -> proxy wins, drop from direct
    conflicts = {h for h in d_full + d_suf if covered(h, set(p_full), set(p_suf))}
    if conflicts:
        log(f"conflict direct-vs-proxy ({len(conflicts)}, proxy wins): {sorted(conflicts)[:10]}")
        d_full = [h for h in d_full if h not in conflicts]
        d_suf = [h for h in d_suf if h not in conflicts]
    # diff direct against MetaCubeX geosite cn only (see DIRECT_COVER)
    cov_full, cov_suf = set(), set()
    try:
        for name in DIRECT_COVER:
            f, s = parse_meta(fetch(META + name.replace("@", "%40") + ".list"))
            cov_full |= f; cov_suf |= s
    except Exception as e:
        log(f"WARN fetch MetaCubeX cover lists failed ({e}); direct product kept full (no diff)")
        cov_full, cov_suf = set(), set()
    before = len(d_full) + len(d_suf)
    d_full = [h for h in d_full if not covered(h, cov_full, cov_suf)]
    d_suf = [h for h in d_suf if not covered(h, cov_full, cov_suf)]
    log(f"direct: {before} hosts, {before - len(d_full) - len(d_suf)} already covered upstream, "
        f"{len(d_full) + len(d_suf)} remain; dropped non-domain {d_drop} steam {s_drop}")
    # drop exact hosts already covered by a suffix entry in the same product
    d_full = [h for h in d_full if not covered(h, set(), set(d_suf))]
    p_full = [h for h in p_full if not covered(h, set(), set(p_suf))]
    direct_lines = dedupe([f"full:{h}" for h in d_full] + [f"domain:{h}" for h in d_suf]
                          + [f"keyword:{k}" for k in d_kw])
    proxy_lines = dedupe([f"full:{h}" for h in p_full] + [f"domain:{h}" for h in p_suf]
                         + [f"keyword:{k}" for k in p_kw])
    log(f"proxy: {len(proxy_lines)} entries; dropped non-domain {p_drop}")
    ok1 = write_product("custom-direct.txt", direct_lines, 100)
    ok2 = write_product("custom-proxy.txt", proxy_lines, 5)
    if ok1 and ok2:
        emit_formats("custom-direct", d_full, d_suf, d_kw, d_ip)
        emit_formats("custom-proxy", p_full, p_suf, p_kw, p_ip)
    return 0 if (ok1 and ok2) else 1

if __name__ == "__main__":
    sys.exit(main())
