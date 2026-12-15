# clash

自用分流规则集仓库。现行体系为 merged-rules 每小时自动合并产物，供 WispBoo 网关及 mihomo / sing-box 客户端订阅。

## merged-rules/（现行，每小时自动更新）

上游 Aethersailor 精选直连/代理名单的合并产物，GitHub Actions 每小时（UTC :17）拉上游 → 与 MetaCubeX 已覆盖部分差集 → 编译全格式 → 有变化才提交。逻辑与格式说明见 [merged-rules/README.md](merged-rules/README.md)。

常用订阅链接（raw 基址 `https://raw.githubusercontent.com/duoluo1234/clash/main/merged-rules/`）：

| 消费者 | 直连 | 代理 |
|---|---|---|
| WispBoo（text） | `custom-direct.txt` | `custom-proxy.txt` |
| mihomo（mrs） | `custom-direct.mrs` | `custom-proxy.mrs` |
| mihomo（yaml） | `custom-direct.yaml` | `custom-proxy.yaml` |
| sing-box（srs） | `custom-direct.srs` | `custom-proxy.srs` |
| sing-box（json 源） | `custom-direct.json` | `custom-proxy.json` |
| 通用 classical 文本 | `custom-direct.list` | `custom-proxy.list` |

另有 `-ip` 版（IP 段）与 `-classical.yaml` 版，见 merged-rules/README.md。内容全部来自上游公开名单，不含个人域名、节点或订阅信息。

## 上游致谢

- [Aethersailor/Custom_OpenClash_Rules](https://github.com/Aethersailor/Custom_OpenClash_Rules) — 精选直连/代理名单来源
- [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) — GEOSITE/GEOIP 覆盖差集基准

## 历史

旧订阅转换模板（ini 二改版及更早的 smart/newsmart 等）已于 2026-12-15 全部清理删除，仓库只保留 merged-rules 体系；需要旧模板时从 git 历史找回。
