# merged-rules

每小时自动合并的上游精选规则集（直连 / 代理分开），供 mihomo、sing-box、WispBoo 引用。

## 来源与合并逻辑

- 上游：[Aethersailor/Custom_OpenClash_Rules](https://github.com/Aethersailor/Custom_OpenClash_Rules)
  的 `Custom_Direct.list`、`Custom_Proxy.list`、`Steam_CDN.list`（域名部分并入直连）。
- 直连产物只与 MetaCubeX/meta-rules-dat 的 geosite `cn` 做差集：已被上游
  geosite cn 收录合并的条目自动退出，其余精选例外全部保留。这样通用客户端
  （mihomo / Clash Verge / FlClash / sing-box 等）只需常规的 GEOSITE,cn
  直连规则即可开箱使用，不必再单独补 apple、onedrive 等直连规则；
  与底座规则重复的条目无害。直连条目数因此比旧口径略增。
- 同一域名同时出现在直连与代理名单时，代理优先。
- GitHub Actions 每小时（UTC :17）拉上游 → 合并 → 编译 → 有变化才提交；
  拉取失败或产物异常时保留上一版。脚本：`merge.py`（纯标准库）。

## 产物

| 文件 | 格式 | 用途 |
|---|---|---|
| `custom-direct.txt` / `custom-proxy.txt` | sing-geosite 文本（domain:/full:/keyword:） | WispBoo 自定义远程订阅 |
| `custom-direct.yaml` / `custom-proxy.yaml` | mihomo domain payload | mihomo rule-provider (behavior: domain) |
| `custom-direct.mrs` / `custom-proxy.mrs` | mihomo domain 二进制 | mihomo rule-provider (format: mrs) |
| `custom-direct-ip.yaml` / `.mrs` | mihomo ipcidr | IP 段（直连含 Steam CDN IP） |
| `custom-direct-classical.yaml` | mihomo classical payload（含 keyword/IP） | mihomo rule-provider (behavior: classical) |
| `custom-direct.list` / `custom-proxy.list` | classical 文本 | 通用 |
| `custom-direct.json` / `custom-proxy.json` | sing-box rule-set 源 | sing-box rule_set (format: source) |
| `custom-direct.srs` / `custom-proxy.srs` | sing-box 二进制 | sing-box rule_set (format: binary) |
| `custom-direct-ip.json` / `.srs` | sing-box ip_cidr | IP 段 |

## 引用示例

mihomo：

```yaml
rule-providers:
  custom-direct:
    type: http
    behavior: domain
    format: mrs
    url: https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct.mrs
    path: ./ruleset/custom-direct.mrs
    interval: 3600
rules:
  - RULE-SET,custom-direct,DIRECT
```

sing-box：

```json
{ "type": "remote", "tag": "custom-direct", "format": "binary",
  "url": "https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct.srs",
  "update_interval": "1h" }
```

WispBoo：自定义规则集 → 远程订阅 →
`https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct.txt`（格式 text）。

注：内容全部来自上游公开名单，不含任何个人域名、节点或订阅信息。
