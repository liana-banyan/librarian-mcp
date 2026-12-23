# Librarian MCP — 预加载目录 (Preload Directory)

**这是什么：** Librarian（图书管理员）所服务的精选规范内容（curated canonical content）。按意图（intent）进行组织，以便 `librarian_context(intent=...)` 能够精准提取调用者所需的内容切片，而不会用无关材料充斥上下文窗口。

由 Bishop B113（2026-04-21）为 Knight K424 实现 `librarian_context` v0.2.0 版本而阶段性搭建。

---

## 术语表 (Terminology Glossary)

- **Preload / Preload Directory:** 预加载 / 预加载目录
- **Canonical / Canonical Content:** 规范的 / 规范内容
- **Intent:** 意图
- **Provenance:** 溯源 / 来源证明
- **Staged / Staged by:** 阶段性搭建 / 由……阶段性搭建
- **Union:** 并集

---

## 目录结构图 (Directory map)

```
preload/
├── README.md                              # 本文件 (English)
├── README.zh-CN.md                        # 简体中文版说明文件
├── r9v2_base.md                           # 基础预加载（始终包含）
├── canonical/
│   ├── canonical_values.yaml              # 机器可读的规范统计数据
│   └── canonical_laws_and_frameworks.md   # 第 1 / 2 / 3 层推理层
├── outreach/
│   ├── opening_gambit_v2.md               # 圈子优先级 + 浪潮时间表
│   └── ...
```

*(注：目录结构与英文版 `preload/README.md` 保持完全一致)*

---

## 意图到目录的映射 `librarian_context(intent=...)`

Knight K424 在 `server.py` 中实现了这些映射：

| 意图 (Intent) | 始终包含 (Always includes) | 可选 / 条件包含 (Optional / conditional)
|---|---|---|
| `""` (空 / 默认) | `r9v2_base.md` | 无（仅基础版；~4,500 个 token） |
| `"canonical"` | `r9v2_base.md` + `canonical/*` | 无 |
| `"outreach"` | `r9v2_base.md` + `canonical/*` + `outreach/*` | 无 |
| `"architecture"` | `r9v2_base.md` + `canonical/*` + `architecture/*` | 无 |
| `"founder_voice"` | `r9v2_base.md` + `founder_voice/*` | 无 |
| `"benchmark"` | `r9v2_base.md` + `benchmark/*` | 无 |
| `"operational"` | `"outreach"` 与 `"canonical"` 的并集 | （简写形式） |

**列表输入**（例如 `intent=["benchmark", "founder_voice"]`）：按每个意图文件的并集，通过路径去重。

**Token 预算：** 如果聚合总量超过 `max_tokens`，则优先截断最低优先级的区域。优先级顺序（从最高到最低）：`r9v2_base.md` > `canonical/` > 意图匹配的文件 > 任何剩余部分。响应中的 `truncation_note` 字段必须指明哪些文件被截断。

---

## 维护者规则 (Rules for maintainers)

1. **切勿在此预加载中放置信件正文。** 标题和主题行可以；正文不行。将尊严与外联（outreach）分离开来。

2. **切勿在此预加载中放置未发布的 FOUNDER_REVIEW 草稿。** 仅限已发布内容。参见 `cephas_registry.md`。

3. **切勿在此预加载中放置机密信息。** 无 API 密钥、无 Supabase 凭据、无内部基础设施 URL。

4. **保持 `r9v2_base.md` 与基准测试的预加载内容完全一致。** 对基础预加载的更改会使 R10 基准测试**失效**。如果需要更新基础版本，请重新构建基准测试。

5. **在每个发布标签处，通过 STUB 文件中记录的 Supabase 查询重新构建** `letter_dispatch_queue_summary_STUB.md` → `letter_dispatch_queue_summary.md`。STUB 是在 git 中发布的版本；填充后的版本在发布时构建并打包到 Python wheel 中。

6. **规范值（数字、名称、短语）必须与规范来源相匹配。** 如果平台将 83.3% 更改为其他任何内容，则此预加载首先更新，而不是最后更新。内存文件具有权威性。

7. **版本控制。** 此预加载随 Python 软件包一起进行版本控制。`librarian-mcp` 的 v0.2.0 版本随附此预加载的 v0.2.0 版本。对意图 API 的破坏性更改需要进行次要版本号升级（minor version bump）。

---

## 来源溯源 (Source provenance)

此预加载中的每个文件均可追溯至规范来源：

- `r9v2_base.md` — 复制自 `librarian-mcp/r10_cross_vendor/r9v2_preload.md`（R10 中使用的准确预加载）
- `canonical/canonical_values.yaml` — 复制自 `librarian-mcp/canonical_values.yaml`
- `canonical/canonical_laws_and_frameworks.md` — 复制自 `BISHOP_DROPZONE/14_CanonicalReferences/`
- `outreach/opening_gambit_v2.md` — 复制自 `BISHOP_DROPZONE/00_FOUNDER_REVIEW/`
- `outreach/witness_program.md` — 复制自 `BISHOP_DROPZONE/00_FOUNDER_REVIEW/`
- `outreach/glass_door_protocol.md` — 复制自 `BISHOP_DROPZONE/12_Innovations_AA/AA_FORMAL_2262_*`
- `architecture/pledge_structure.md` — 复制自 `BISHOP_DROPZONE/12_Innovations_AA/AA_FORMAL_2260_*`
- `architecture/medallion_sponsorship.md` — 复制自 `BISHOP_DROPZONE/05_Puddings/PUDDING_76_*`
- `benchmark/eyewitness_results_b111.md` — 复制自 `BISHOP_DROPZONE/00_FOUNDER_REVIEW/`
- `founder_voice/*.md` — 由 B113 综合 Bishop 外部内存 (`~/.claude/projects/.../memory/project_*.md`) 生成
- `founder_voice/three_clock_timeline.md` — 由 B113 从规范片段综合生成
- `architecture/ip_load_balancing.md`, `pedestal_stake.md` — 由 B113 从规范法律 + 外部内存综合生成
- `benchmark/r9_technical_brief.md`, `75q_bank_overview.md`, `grading_rubric.md`, `posture_disclosure.md` — 由 B113 从 R10 方法论 + 外部内存综合生成

所有综合生成的文件均完整保留了规范语言（Keystones、规范数字、规范名称）。较轻量的主体材料（描述性散文）由 Bishop 起草。

---

*关于许可和使用，请参阅顶级目录下的 `LICENSE` 和 `README.md`。*
