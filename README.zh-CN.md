# Librarian MCP

[English](README.md) | 简体中文

```bash
pip install librarian-mcp
```

[![PyPI version](https://img.shields.io/pypi/v/librarian-mcp.svg)](https://pypi.org/project/librarian-mcp/)
[![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-blue.svg)](LICENSE)
[![Pledged Commons](https://img.shields.io/badge/Pledged-Commons-green.svg)](https://liana-banyan.com/pledge)
[![CI](https://github.com/liana-banyan/librarian-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/liana-banyan/librarian-mcp/actions/workflows/ci.yml)
[![GitHub stars](https://img.shields.io/github/stars/liana-banyan/librarian-mcp.svg?style=social)](https://github.com/liana-banyan/librarian-mcp)

**一个真实的、可测量的"更大上下文窗口"替代方案。**
以预先策展的规范记忆、散文/代码溯源校验与基准指标为核心，作为 [Model Context Protocol](https://modelcontextprotocol.io) 服务器交付，可在 Claude Code、Cursor、VSCode（通过 Continue）以及任何支持 MCP 的客户端中使用。

**[无需安装即可试用 →](https://librarian.the2ndsecond.com)**

## 它做什么

五个工具，全部通过 MCP 暴露：

| 工具 | 作用 | 引入版本 |
|---|---|---|
| **`librarian_context`** | 按查询意图加载的规范记忆包。根据您的查询意图（outreach、architecture、benchmark、founder voice 等）加载策展好的预加载内容，消除"到第 21 个提示词就遗忘"的失效模式。 | v0.1.0（占位），**v0.2.0**（感知意图） |
| **`prose_provenance`** | 两份文档版本之间的确定性漂移检测。捕获被悄然删去的声音锚点、过期的规范数值、章节变动与语域偏移。 | v0.1.0 |
| **`record_measurement`** | 将单条基准测量（vendor、model、condition、accuracy、cost、latency）记录到本地 JSONL。 | **v0.2.0** |
| **`metrics_summary`** | 按厂商和模型聚合已记录的测量。展示准确率提升、成本节省与缓存命中率。 | **v0.2.0** |
| **`opt_in_share`** | 切换匿名指标共享开关。默认关闭。Commons 仪表盘 POST 端点将在后续版本提供。 | **v0.2.0** |

## 我们为什么构建它

独立测得的结果（Eyewitness Benchmark R10，2026 年 4 月，四个厂商的八个模型，1,200 次评分调用，评分者间一致性 kappa 0.883/0.850）：

- **不使用 Librarian（COLD）：** 平均正确率 8.7%
- **使用 Librarian（HOT）：** 平均正确率 94.8% —— **提升 86.1 个百分点**
- **最便宜的 Haiku 4.5 与最贵的 Opus 4.7 打平**，成本相差 19 倍
- **每美元算力换来的正确答案多 4.3 倍**

将同一架构应用于 Microsoft Copilot 的推理路径，估计每年可回收约 **$750M** 的浪费；应用于 Anthropic 的开发者工具，约为 **~$130M/年**。完整方法见 R9 Empirical Test Companion Paper。

## `librarian_context` —— 意图 API

```python
librarian_context(intent="outreach", max_tokens=16000)
```

| 意图 | 加载内容 | 约 token 数 |
|---|---|---|
| `""`（默认） | 仅基础 R9-v2 预加载 | ~4,500 |
| `"canonical"` | 基础 + 规范值 + 规范法则 | ~15,000 |
| `"outreach"` | 基础 + 规范 + Opening Gambit + 信函队列 + Cephas + Glass Door + Witness | ~30,000 |
| `"architecture"` | 基础 + 规范 + Pledge + IP split + Medallion + Pedestal Stake | ~20,000 |
| `"founder_voice"` | 基础 + Rhetorical Keystones + Pine Books + Anachronism + Cloyd + Three-clock | ~10,000 |
| `"benchmark"` | 基础 + R10 结果 + R9 简报 + 75-Q 题库 + 评分标准 + 立场披露 | ~10,000 |
| `"operational"` | `outreach` + `canonical` 的并集 | ~30,000 |

**列表输入**用于并集查询：`intent='["benchmark", "founder_voice"]'`

返回：
```json
{
  "packet": "...markdown...",
  "sections_included": ["r9v2_base.md", "canonical/canonical_values.yaml", ...],
  "token_count": 14832,
  "source_version": "a1b2c3d4e5f6",
  "truncation_note": null
}
```

## `metrics_summary` —— Schema

```json
{
  "total_calls": 1200,
  "per_vendor": {
    "anthropic": {
      "calls": 600,
      "hot_accuracy": 95.3,
      "cold_baseline_est": 8.2,
      "dollars_saved_est": 42.17,
      "cache_hit_rate": 50.0
    }
  },
  "per_model": {
    "claude-haiku-4-5-20251001": { "..." : "..." }
  },
  "cumulative_hot_accuracy": 94.8,
  "cumulative_cold_baseline_est": 8.7,
  "cumulative_dollars_saved_est": 127.50,
  "opt_in_share": false,
  "since": "all_time"
}
```

## 定价

| 层级 | 适用对象 | 价格 |
|---|---|---|
| **Pledged Commons** | 任何经 IRS 核验 EIN（或同等国际证明）的非营利组织、合作社、学术机构或公共服务组织 | **永久 $0。** 完整功能集。受 Cooperative Defensive Patent Pledge 保护。 |
| **Individual** | 个人开发者 | $0（社区版，本仓库）供本地使用；托管多仓库上下文与团队共享为 $15/月 |
| **Team** | 2–50 席位 | $10/席位/月（最低 $50） |
| **Enterprise** | 50+ 席位、定制规范 schema、审计日志、SAML、支持 | 联系洽谈。通常为 $50–100/席位/月。 |

**商业层级为 commons 付费。** 无拨款、无风投、无攫取式利润。运营成本加 20%。仅此而已。

## 为什么是 MCP（而不是 Cursor 扩展）

因为您不该被迫在 AI 助手之间二选一。MCP 服务器可跨 Claude Code、Cursor（v0.45+）、Continue（VSCode / JetBrains）、Zed，以及路线图中的每一个支持 MCP 的客户端工作。一个服务器，全部工具。

## 安装

### 快速开始（本地，Python 3.10+）

```bash
git clone https://github.com/liana-banyan/librarian-mcp.git
cd librarian-mcp
pip install -e .
librarian-mcp  # starts on stdio for MCP clients
```

### 带可选依赖

```bash
pip install -e ".[all]"   # tiktoken (accurate token counts) + anthropic + pyyaml
pip install -e ".[dev]"   # + pytest, ruff, mypy for development
```

### Claude Code

```bash
claude mcp add librarian python -m librarian_mcp
```

### Cursor

在 `~/.cursor/mcp.json` 中添加：
```json
{
  "mcpServers": {
    "librarian": {
      "command": "python",
      "args": ["-m", "librarian_mcp"]
    }
  }
}
```

### Continue（VSCode / JetBrains）

参见 [docs/continue-integration.md](docs/continue-integration.md)。

## 开发

```bash
pip install -e ".[dev,all]"
ruff check src/ tests/          # lint
mypy --strict src/librarian_mcp/  # type check
pytest -v                        # test (34 tests)
```

## 状态

**2026 年 4 月 21 日 —— v0.2.0。** 感知意图的 `librarian_context` 已上线，附带经 R10 验证的预加载包。基准测量记录已上线。Prose Provenance 工具升级至 v0.2.0。PyPI 名称 `librarian-mcp` 已保留。CI/CD 已分阶段就绪。

## 术语表（简体中文）

| 英文术语 | 简体中文译法 | 说明 |
|---|---|---|
| preload | 预加载内容 | 按意图加载的策展规范语料，不作逐字机器翻译 |
| provenance | 溯源 | 校验文本与规范来源之间是否发生漂移 |
| intent | 意图 | `librarian_context` 的路由参数，决定加载哪些语料 |
| canonical | 规范 | 经策展、作为基准的真值内容或数值 |
| Commons | Commons（公有共享） | 由商业层级供养的免费公共层级 |

## 许可

[AGPL-3.0](LICENSE)。付费层级的商业许可是独立协议；Pledged Commons 层级受 AGPL 与 [Cooperative Defensive Patent Pledge](https://liana-banyan.com/pledge) 共同覆盖。

## 联系

- 通用：hello@liana-banyan.com
- 企业：enterprise@liana-banyan.com
- 新闻 / AI 政策 / 数据中心替代方案问题：press@liana-banyan.com
- 创始人：Jonathan Jones，Founder & General Manager，Liana Banyan Corporation（Wyoming C-Corp）

## 参与贡献

我们欢迎贡献 —— 代码、语料预加载、基准复现与研究扩展。

- **[BOUNTIES.md](BOUNTIES.md)** —— 针对特定贡献的付费赏金，从 $25 `good-first-bounty` 到 $500 深度赏金
- **[BUILDING_TOGETHER.md](BUILDING_TOGETHER.md)** —— 运行、扩展与向上游贡献的指南

---

*"You build the Features — We're building the Board."*

**Pledged into the commons. For the Keep.**
