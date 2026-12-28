# shadowrocket-rules

Shadowrocket 和 Clash / Mihomo 的个人分流规则。请只改规则源；脚本生成客户端规则及根目录兼容副本。现有订阅地址不用换。

## 客户端怎么用

规则只贴一次，之后改源文件由 Actions 自动更新。规则里的 AI 策略名固定为 `ISP`，节点本身（含凭据）各客户端本地配置。

| 客户端 | 贴什么 | 说明 |
| --- | --- | --- |
| Clash Party / mihomo | 订阅链接 + 覆写 [clash/override.yaml](https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/clash/override.yaml) | 覆写新建为「远程 YAML」后打开「全局启用」；内含 7 个 rule-provider 和 7 条前置规则（`personal-direct → DIRECT`，6 个 AI 规则集 → `ISP`）。本地再建一个 YAML 覆写提供名为 `ISP` 的 socks5 节点即可 |
| Shadowrocket | 模块 `direct.sgmodule` + `ai-isp.sgmodule`（根目录兼容地址） | App 内自建节点/策略命名为 `ISP` |

## 源文件与生成产物

| 规则 | 编辑此文件 | 脚本与产物 |
| --- | --- | --- |
| DIRECT | [shadowrocket/direct.sgmodule](shadowrocket/direct.sgmodule) 的手工 `[Rule]` 段 | [sync_direct.py](scripts/sync_direct.py) 生成 `clash/direct.list`，同步根目录 `direct.sgmodule` |
| AI ISP 自定义域名 | [clash/isp-custom.list](clash/isp-custom.list) | Clash provider 直接读取；[update_ai_isp.py](scripts/update_ai_isp.py) 同时读取该源与上游规则，生成 `shadowrocket/ai-isp.sgmodule` 和根目录 `ai-isp.sgmodule` |
| AI ISP 许可 | [shadowrocket/ai-isp.LICENSE](shadowrocket/ai-isp.LICENSE) | `update_ai_isp.py` 同步根目录 `ai-isp.LICENSE` |

AI 域名**不在 Shadowrocket 生成文件中维护**。`example.com` 表示精确域名，`+.example.com` 匹配根域及子域。DIRECT 源的 Loyalsoldier 管理区由 [refresh_upstream.py](scripts/refresh_upstream.py) 更新；请勿手动修改管理区。

## 继续使用原订阅地址

- Clash DIRECT：[clash/direct.list](https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/clash/direct.list)
- Clash 自定义 AI：[clash/isp-custom.list](https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/clash/isp-custom.list)
- Shadowrocket 根目录兼容地址：[direct.sgmodule](https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/direct.sgmodule) · [ai-isp.sgmodule](https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/ai-isp.sgmodule) · [ai-isp.LICENSE](https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/ai-isp.LICENSE)

## 本地维护

```bash
python3 scripts/sync_direct.py
python3 scripts/sync_direct.py --check
python3 scripts/update_ai_isp.py
```

最后一条命令需要联网获取上游 AI 规则。若要刷新 DIRECT 管理区，先运行 `python3 scripts/refresh_upstream.py`，再同步和检查。GitHub Actions 按[刷新上游](.github/workflows/refresh-upstream.yml)、[同步 DIRECT](.github/workflows/sync-direct.yml)、[更新 AI ISP](.github/workflows/update-ai-isp.yml)分开执行，不改 Clash Profile、DNS、代理组或客户端规则优先级。是否命中以客户端连接日志为准。
