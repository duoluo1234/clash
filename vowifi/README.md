# VoWiFi (Wi-Fi Calling) 规则集

按国际 3GPP 标准（`pub.3gppnetwork.org` + 国家 MCC）划分的 VoWiFi 分流规则集，供 WispBoo / m@m Gateway / Mihomo / OpenClash / sing-box / Surge 远程订阅。

链接基址：`https://raw.githubusercontent.com/duoluo1234/clash/main/vowifi/`

| 规则集 | 适用范围 | 建议策略 | WispBoo / 文本订阅 | Mihomo / Clash |
|---|---|---|---|---|
| `vowifi-cn` | 中国大陆运营商 (`mcc460`) | `DIRECT` | `vowifi-cn.txt` | `vowifi-cn-classical.yaml` |
| `vowifi-uk` | 英国运营商 (`mcc234` + Vodafone ePDG) | 欧洲节点 | `vowifi-uk.txt` | `vowifi-uk-classical.yaml` |
| `vowifi-us` | 美国运营商 (`mcc310`/`mcc311`) | 美国节点 | `vowifi-us.txt` | `vowifi-us-classical.yaml` |
| `vowifi-hk` | 香港运营商 (`mcc454`) | 香港节点 | `vowifi-hk.txt` | `vowifi-hk-classical.yaml` |
| `vowifi-all` | 其他国家 VoWiFi 兜底 | 代理组 | `vowifi-all.txt` | `vowifi-all-classical.yaml` |

## 注意事项
1. VoWiFi 底层使用 **IPsec NAT-T（UDP 500 / 4500）**，目标代理节点需开启 UDP 转发。
2. 建议将 `+.pub.3gppnetwork.org` 加入客户端 `fake-ip-filter`，提升 IKEv2 隧道重连稳定性。
3. 规则优先级：`vowifi-cn`（直连）→ `vowifi-uk` / `vowifi-us` / `vowifi-hk` → `vowifi-all`。
