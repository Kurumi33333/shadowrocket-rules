# shadowrocket-rules

个人 Shadowrocket 与 Clash / Mihomo 分流规则。规则源、生成文件和自动化脚本分开存放；旧订阅地址继续兼容。

## 目录结构

- clash/
  - direct.list：由 Shadowrocket DIRECT 源生成
  - isp-custom.list：自定义 AI ISP 域名源
- shadowrocket/
  - direct.sgmodule：DIRECT 规则唯一源，手工维护
  - ai-isp.sgmodule：AI ISP 模块，由脚本生成
  - ai-isp.LICENSE：AI ISP 上游规则许可
- scripts/
  - refresh_upstream.py：更新精简版国内直连规则
  - sync_direct.py：生成 Clash DIRECT 列表并同步旧链接
  - update_ai_isp.py：生成 AI ISP 模块并同步旧链接
- .github/workflows/：GitHub Actions 自动执行入口
- 根目录兼容文件：direct.sgmodule、ai-isp.sgmodule、ai-isp.LICENSE

## 规则源与订阅地址

### Clash / Mihomo

- DIRECT 规则订阅：clash/direct.list，由 shadowrocket/direct.sgmodule 生成。
- 自定义 AI ISP 规则：clash/isp-custom.list，由 Clash Profile 的 isp-custom provider 读取。
- 现有 Profile URL 保持不变：

  https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/clash/direct.list

  https://raw.githubusercontent.com/Kurumi33333/shadowrocket-rules/main/clash/isp-custom.list

### Shadowrocket

正式维护文件位于 shadowrocket/。为兼容已经添加到 Shadowrocket 的旧订阅，仓库根目录继续保留以下同内容副本：

- direct.sgmodule
- ai-isp.sgmodule
- ai-isp.LICENSE

因此原来的 Raw URL 不需要更换。不要直接编辑根目录兼容副本，应修改 shadowrocket/ 内的正式源，再由脚本同步。

## 维护方式

### 1. DIRECT 规则

- 手工规则只修改 shadowrocket/direct.sgmodule 的 [Rule] 段。
- 不要手动修改 BEGIN/END MANAGED LOYALSOLDIER DIRECT 管理区。
- scripts/refresh_upstream.py 从 Loyalsoldier 上游筛选明确允许的国内服务域名；不导入 Apple、Google、GitHub 或 AI 平台规则。
- scripts/sync_direct.py 根据正式源生成 clash/direct.list，并同步根目录旧地址 direct.sgmodule。

手动执行：

    python3 scripts/refresh_upstream.py --self-test
    python3 scripts/refresh_upstream.py
    python3 scripts/sync_direct.py
    python3 scripts/sync_direct.py --check

提交 shadowrocket/direct.sgmodule 后，GitHub Actions 会自动生成并同步 Clash 文件及旧地址副本；上游精简规则每日自动刷新。

### 2. AI ISP 规则

- 自定义域名只维护在 clash/isp-custom.list。
- example.com 表示精确域名；+.example.com 表示该域名及其子域。
- Clash Profile 通过 isp-custom provider 下载该文件；全局扩展脚本负责将该规则集指向 YouProxy-US。
- scripts/update_ai_isp.py 读取自定义域名，并合并 MetaCubeX 的 OpenAI、Google Gemini、Meta、Anthropic 规则，生成 shadowrocket/ai-isp.sgmodule，同时更新根目录旧订阅副本和旧许可文件副本。

**自动更新：** 修改 clash/isp-custom.list 并推送到 main 后，GitHub Actions 会自动运行 scripts/update_ai_isp.py，校验上游规则，生成 Shadowrocket 模块并同步根目录兼容副本。修改生成脚本或正式 LICENSE 文件也会触发更新。生成结果一致性检查失败时，工作流会报错，不会提交不一致的文件。

手动执行：

    python3 scripts/update_ai_isp.py

也可以在 GitHub 仓库的 Actions → Update Shadowrocket AI ISP module → Run workflow 手动触发。

注意：该工作流负责生成 Shadowrocket AI ISP 模块和根目录兼容副本；不会修改 Clash Profile 或全局扩展脚本。Clash 的 isp-custom 规则提供者仍按自身更新间隔获取 clash/isp-custom.list。

## 自动化

- .github/workflows/refresh-upstream.yml：每日刷新精简版国内 DIRECT 规则，并运行生成与一致性检查。
- .github/workflows/sync-direct.yml：正式 DIRECT 源或生成脚本变化时，同步 Clash 列表及根目录旧订阅副本。
- .github/workflows/update-ai-isp.yml：自定义 AI ISP 规则源、生成脚本或正式许可文件变化时，自动生成 Shadowrocket AI ISP 模块并同步旧订阅副本。
- 工作流文件必须保留在 .github/workflows/，这是 GitHub Actions 的固定识别目录。

## 规则原则

- 只维护明确需要的域名规则，不添加 catch-all。
- 不改 DNS、GEOIP、FINAL、代理组或机场订阅。
- 规则是否实际命中，以客户端连接日志为准。
- 生成文件不要手动编辑；修改正式源后运行脚本生成。
