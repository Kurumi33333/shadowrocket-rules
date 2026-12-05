# shadowrocket-rules

## DIRECT rules / 直连规则

- 唯一规则源：[direct.sgmodule](direct.sgmodule)（Shadowrocket）。
- 自动生成：[clash/direct.list](clash/direct.list)（Mihomo / Clash Verge，classical、text 格式）。
- 个人规则仍只修改 `direct.sgmodule` 中的 `[Rule]` 段，避开 `BEGIN/END MANAGED LOYALSOLDIER DIRECT` 自动管理区。提交至 main 后 GitHub Actions 自动同步 Clash 文件。不要手动修改生成文件。
- 本地生成：`python3 sync_direct.py`；检查：`python3 sync_direct.py --check`。
- 当前转换支持 DOMAIN 和 DOMAIN-SUFFIX 的 DIRECT 规则；遇到不支持的语法会报错而不是静默丢弃。
- Clash 的 rule-provider 应使用 `behavior: classical`、`format: text`，并通过 `RULE-SET,<provider>,DIRECT` 指定策略。
- 原有订阅 URL 不变；客户端需刷新规则后生效。

## AI ISP 分流（Clash 自定义规则源）

- Clash / Mihomo 的自定义 AI ISP 域名源为 `clash/isp-custom.list`，由 Profile 中的 `isp-custom` rule-provider 读取（`behavior: domain`、`format: text`）。
- 全局扩展脚本将 AI 规则集注入 Clash 规则列表，并将 `isp-custom` 指向 `YouProxy-US`。确保全局脚本已启用，且 AI 规则位于通用 Google 规则之前。
- `clash/isp-custom.list` 支持两种写法：`example.com` 表示精确域名，`+.example.com` 表示域名及其子域。不要写 Clash 的完整 `DOMAIN,...` 规则；该文件是 `behavior: domain` 的纯域名列表。
- Shadowrocket 的 `ai-isp.sgmodule` 是生成结果，不是手工维护的源文件。`update_ai_isp.py` 从 `clash/isp-custom.list` 读取自定义域名，并合并 MetaCubeX 的 OpenAI、Google Gemini、Meta、Anthropic 规则，生成 Shadowrocket 可用格式。
- 修改自定义域名后：提交 `clash/isp-custom.list`；Clash 客户端刷新 `isp-custom` provider；运行 `python3 update_ai_isp.py` 重新生成 `ai-isp.sgmodule`。不要手动编辑生成后的模块。


## Loyalsoldier 国内直连（精简版）

- 上游：[Loyalsoldier/surge-rules](https://github.com/Loyalsoldier/surge-rules) 的 [direct.txt](https://raw.githubusercontent.com/Loyalsoldier/surge-rules/release/ruleset/direct.txt)，不全量导入。
- `refresh_upstream.py` 只选取明确允许的国内服务域名及子域，按域名边界匹配、去重、消除已覆盖的子域；最多新增 512 条。新增国内服务范围需要显式维护脚本中的 ALLOW，不是完整国内域名库。
- 不添加 Apple / Google / GitHub / AI 平台等域名，不改变 DNS、GEOIP、FINAL、代理组或独立 AI ISP 模块。已有个人规则优先且不被删除；腾讯等允许范围内的域名（含子域）将按上游直连。
- 工作流每日自动拉取，验证后重新生成 Shadowrocket 和 Clash 文件；下载或校验失败不会发布新文件，保留上次结果。已有订阅 URL 保持不变。
- 手动更新：`python3 refresh_upstream.py --self-test`、`python3 refresh_upstream.py`、`python3 sync_direct.py`、`python3 sync_direct.py --check`。
- 规则生效前请核对客户端优先级；如果机场有更早的匹配规则，仍可能抢先命中。新增规则的命中率、实际网络表现需用客户端日志验证。
