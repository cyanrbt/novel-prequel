# 《神秘复苏前传：张洞传》创作引擎手册

本手册说明项目当前的极简人读创作管线、权威资产边界、确定性保护规则与命令行工具。平台无关入口见 [`WORKFLOW.md`](WORKFLOW.md)，多故事包解耦说明见 [`docs/project-packages.md`](docs/project-packages.md)。

## 核心原则

1. **脊柱驱动**：剧情推进唯一权威是 [`novel/plots/spine.md`](novel/plots/spine.md)；已晋级的正式正文与 [`novel/state/current.json`](novel/state/current.json) 高于一切未发生的参考大纲。
2. **语感优先**：Writer 严格对齐经人工校准为 `READY` 的 [`novel/style/reference_voice_profile.md`](novel/style/reference_voice_profile.md)（透明大白话、显性逻辑复盘、极简静态违和、呼吸式分段）与 [`novel/style/user_taste_contract.json`](novel/style/user_taste_contract.json)，彻底屏弃冗长的字段填表与机械引文核账。
3. **人读把关**：默认生产模式为 `human_close_read`（五句规划 → 一稿草稿 → 用户通读 → 定向一改 → 原子晋升）。不再用自动打分或盲审门禁替代真人读感。
4. **底线确定性守护**：Python 脚本不启动模型，只负责时代禁入词、越视角禁语、字数边界、章节连续性校验以及正式文件与状态的原子事务写入。
5. **实验隔离**：文风盲选校准（`style-calibration.md`）与场景生成机制对比实验（`scene-generation-experiment.md`）作为可选研究工具保留在隔离工作区，不干扰日常连载主线。

## 权威文件职责

以下为张洞故事包（[`stories/zhangdong/project.json`](stories/zhangdong/project.json)）的核心资产路径：

| 文件 | 职责 | 更新时机 |
|---|---|---|
| `novel/plots/spine.md` | 唯一剧情脊柱、卷出口与五句规划准则 | 卷级方向调整时 |
| `novel/state/current.json` | 当前章号、年代、人物状态、已知信息与伏笔记录 | 正式章节原子晋升时 |
| `novel/style/reference_voice_profile.md` | 正向文风画像与原创语流示范切片（`READY`） | 文风微调确认后 |
| `novel/style/user_taste_contract.json` | 用户累计审美契约与确定性检查项 | 用户明确新增偏好时 |
| `novel/rules/rulebook.md` | 正典一致性、灵异底层规则与发布红线 | 规则修订后 |
| `novel/knowledge/canon_registry.json` | A/B/C 三级正典事实与年代禁入词表 | 设定考据更新后 |
| `novel/characters/` | 张洞与核心配角人物设定卡 | 人物弧光调整时 |
| `novel/chapters/vol_NN/draft_chapter_NNN.txt` | 待用户审读的当前章草稿 | 执行 `next-chapter` 时 |
| `novel/chapters/vol_NN/chapter_NNN.txt` | 已通过人工确认并原子入库的正式章节 | 执行 `accept --draft` 时 |
| `novel/full_novel.txt` | 无空行连续阅读合订本 | 执行 `merge` 时 |

## 日常连载管线

```text
status / preflight 预检
  ↓
Planner 输出本章五句规划（要什么 / 误会什么 / 谁在行动 / 禁出什么 / 章末惦记谁）
  ↓
Writer 按正向文风画像与示范切片写出一稿 draft_chapter_NNN.txt
  ↓
用户直接通读草稿并给出读感反馈
  ↓
按反馈精修定稿 → orchestrator.py accept --draft 确定性红线校验 + 原子晋升
  ↓
更新正式章节 + 元数据 + current.json + memory_index.json
```

## 确定性红线检查（`lint` / `accept --draft`）

Python 工具在晋升前只拦截真正的硬伤，不干涉正常文学表达：

- 标题章号与 `next_chapter` 一致，非占位文本；
- 字数位于安全范围（2500—8000 汉字，目标区间 3200—5000 汉字）；
- 不包含当前年代禁入人物或现代概念（`era_bans`）；
- 不包含硬性越视角套话（如“他不知道的是”“与此同时，在另一边”）；
- 与最近五章无整段原样复制；
- 状态增量中的伏笔 ID 与里程碑 ID 在注册表中合法存在。

## 命令行参考

规划、写作与修改由当前 Agent 按 `WORKFLOW.md` 执行；Python 只做确定性校验和事务操作，不启动模型。

```bash
# 查看当前连载进度与待审草稿状态
python3 scripts/orchestrator.py status

# 执行完整写前预检
python3 scripts/orchestrator.py preflight

# 检查平台无关工作流与协议完整性
python3 scripts/orchestrator.py workflow-check

# 对任意草稿单独执行确定性红线扫描
python3 scripts/orchestrator.py lint novel/chapters/vol_01/draft_chapter_002.txt --year 1911 --chapter 2

# 将用户已确认的草稿原子晋升为正式章节（可附带同目录 .state.json 状态增量）
python3 scripts/orchestrator.py accept --draft

# 兼容接口：提升隔离工作区中的候选尝试
python3 scripts/orchestrator.py accept --candidate 2

# 对最近正式章节执行静态复查
python3 scripts/orchestrator.py review --last 5

# 从正式章节生成连续阅读合订本
python3 scripts/orchestrator.py merge

# 从 current.json.bak 恢复状态
python3 scripts/orchestrator.py recover

# 运行全部自动测试
python3 -m unittest discover -v
```
