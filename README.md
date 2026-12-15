# clash

自用分流规则集仓库。现行体系为 merged-rules 每小时自动合并产物，供 WispBoo 网关及 OpenClash / mihomo / sing-box 等客户端订阅。

这套规则是干什么的：上游精选的「该直连却常被误判代理」和「该代理却常被误判直连」的例外名单，每小时自动跟上游同步、自动剔除已被 geosite cn 收录的条目（差集只对 cn，其余精选例外全保留，通用客户端开箱即用、不挑底座）。把它加在你现有规则的前面即可，不用改你原来的分流逻辑。

## 先选你的软件，抄对应链接

链接基址：`https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/`

| 你的软件 | 直连规则用这个 | 代理规则用这个 |
|---|---|---|
| WispBoo | `custom-direct.txt` | `custom-proxy.txt` |
| OpenClash / mihomo / Clash Verge / FlClash | `custom-direct-classical.yaml` | `custom-proxy-classical.yaml` |
| sing-box | `custom-direct.srs` | `custom-proxy.srs` |
| Surge / Loon / Shadowrocket | `custom-direct.list` | `custom-proxy.list` |

完整链接就是基址 + 文件名，例如直连 classical 版：
`https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct-classical.yaml`

下面按软件给出傻瓜步骤，照抄即可。注意两条通用原则：

1. **顺序**：这两条规则要放在你现有规则的**前面**（至少在 `GEOSITE,cn`、`GEOIP,CN`、`MATCH` 之前），否则会被前面的大类规则先命中，等于没加。代理和直连之间，代理放前面。
2. **代理组名**：示例里的 `你的代理组` 要换成你配置里实际的代理组名字（比如 `🚀 手动选择`、`Proxy`、`节点选择`）。

## WispBoo

1. 打开 WispBoo 面板 → 规则集 → 自定义规则集 → 添加远程订阅。
2. 名称填 `精选直连（Custom Direct）`，URL 填 `https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct.txt`，格式选 text，保存。
3. 同样再添加一个：名称 `精选代理（Custom Proxy）`，URL 换成 `custom-proxy.txt`。
4. 到规则表里添加两条规则：精选代理 → 你的代理组，精选直连 → 直连；把这两条拖到中国大陆/兜底规则之前。

## OpenClash / mihomo / Clash Verge / FlClash

在你的配置文件里加入下面两段（已有 `rule-providers:` 就把两个条目并进去，不要重复写键名）：

```yaml
rule-providers:
  custom-direct:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct-classical.yaml
    path: ./ruleset/custom-direct-classical.yaml
    interval: 3600
  custom-proxy:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-proxy-classical.yaml
    path: ./ruleset/custom-proxy-classical.yaml
    interval: 3600
```

然后在 `rules:` 的**最前面**加两行（`你的代理组` 换成实际组名）：

```yaml
rules:
  - RULE-SET,custom-proxy,你的代理组
  - RULE-SET,custom-direct,DIRECT
  # ↓ 下面是你原来的规则，不要动
```

保存后重启/重载配置。`interval: 3600` 表示每小时自动更新一次，和仓库的合并节奏一致。

OpenClash 用户注意：如果你用的是订阅转换模板，不要直接改生成的配置文件（更新订阅会被覆盖），把上面两段加到模板里，或者用 OpenClash 的覆写/自定义规则功能加入。

想用体积更小的二进制格式也可以：把 `behavior: classical, format: yaml` 换成 `behavior: domain, format: mrs`，URL 换成 `custom-direct.mrs` / `custom-proxy.mrs`。但 mrs 版只有域名，关键词和 IP 段不在里面，一般用户用 classical 版一步到位。

## sing-box

在配置的 `route` 里加入：

```json
{
  "route": {
    "rule_set": [
      {
        "type": "remote",
        "tag": "custom-proxy",
        "format": "binary",
        "url": "https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-proxy.srs",
        "update_interval": "1h"
      },
      {
        "type": "remote",
        "tag": "custom-direct",
        "format": "binary",
        "url": "https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct.srs",
        "update_interval": "1h"
      }
    ],
    "rules": [
      { "rule_set": "custom-proxy", "outbound": "你的代理出站" },
      { "rule_set": "custom-direct", "outbound": "direct" }
    ]
  }
}
```

`你的代理出站` 换成你配置里代理 outbound 的 tag。这两条 rules 放在你原有 rules 的前面。IP 段另有 `custom-direct-ip.srs` / `custom-proxy-ip.srs`，需要再按同样方式加。

## Surge / Loon / Shadowrocket

在规则段最前面加两行（`你的代理组` 换成实际策略组名）：

```ini
RULE-SET,https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-proxy.list,你的代理组
RULE-SET,https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/custom-direct.list,DIRECT
```

## 全部格式一览

| 文件 | 格式 | 谁用 |
|---|---|---|
| `custom-direct.txt` / `custom-proxy.txt` | sing-geosite 文本 | WispBoo |
| `custom-direct-classical.yaml` / `custom-proxy-classical.yaml` | mihomo classical（含关键词/IP） | OpenClash / mihomo（推荐） |
| `custom-direct.yaml` / `custom-proxy.yaml` | mihomo domain | mihomo rule-provider (behavior: domain) |
| `custom-direct.mrs` / `custom-proxy.mrs` | mihomo 二进制 | mihomo rule-provider (format: mrs) |
| `custom-direct-ip.yaml` / `.mrs` | mihomo ipcidr | IP 段（直连含 Steam CDN IP） |
| `custom-direct.srs` / `custom-proxy.srs` | sing-box 二进制 | sing-box rule_set |
| `custom-direct.json` / `custom-proxy.json` | sing-box 源格式 | sing-box rule_set (format: source) |
| `custom-direct-ip.json` / `.srs` | sing-box ip_cidr | IP 段 |
| `custom-direct.list` / `custom-proxy.list` | classical 文本 | Surge / Loon / Shadowrocket |

合并逻辑与来源说明见 [merged-rules/README.md](merged-rules/README.md)。

## 上游致谢

- [Aethersailor/Custom_OpenClash_Rules](https://github.com/Aethersailor/Custom_OpenClash_Rules) — 精选直连/代理名单来源
- [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) — geosite cn 差集基准

内容全部来自上游公开名单，不含个人域名、节点或订阅信息。旧订阅转换模板已于 2026-12-15 清理删除，需要时从 git 历史找回。
