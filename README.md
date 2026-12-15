# clash

jin 的分流规则与订阅模板仓库。现行主力是家里 WispBoo 网关，OpenClash 模板为冷备回滚路。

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

## 订阅转换模板（冷备）

基于 Aethersailor「重度分流版」二次定制，上游 63 条 ruleset 保留，新增 ⭐ 自定义组与自定义 ruleset（指向本仓库 `rule/Custom_User_Classical.yaml`，改名单即生效）：

- 故障转移版：https://raw.githubusercontent.com/duoluo1234/clash/main/Custom_Clash_Full_Fallback_Custom.ini
- 手动选择版：https://raw.githubusercontent.com/duoluo1234/clash/main/Custom_Clash_Full_Custom.ini

用法：订阅转换时把 config 参数换成上面的链接。自定义规则往 `rule/Custom_User_Classical.yaml` 的 payload 里加（每行一条、不写目标组），命中走 ⭐ 自定义 组。

- `openclash_custom_rules.list` — OpenClash 自定义规则位同源副本，现为空（2026-11-12 撤掉 WebRTC/STUN/QUIC 拦截，旧内容在 git 历史 commit 21e97109）。

## archive/（历史模板）

2024–2026 年间的旧订阅模板（clash、smart、newsmart、fullclash2、mihomo 原生模板等），无现行引用，留作回滚参考，见 [archive/README.md](archive/README.md)。

## 历史要点

- 2026-11-11：二改 ini 上线 .2 OpenClash（custom_template_url 指向故障转移版），验收 56 组/89 规则；同日删 8 个空国家组（订阅只有港/美/日/新/台有节点）。
- 2026-11-12：删其他地区/家宽/低倍率三组，新增共享 🛟 全局兜底组；WebRTC 规则组几经增删后整体撤销，openclash_custom_rules.list 清空。
- 2026-12-15：新增 merged-rules 每小时合并流水线，WispBoo 改挂 GitHub raw 订阅；仓库清理，旧模板归档、重复废稿删除。
