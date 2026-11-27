# 章节晋升工作流

本工作流支持两种晋升来源：**现行默认的人读草稿直接晋升（`accept --draft`）**，以及兼容历史工作区审查工件的候选晋升（`accept` / `accept --candidate`）。

## 方式一：现行人读草稿晋升（推荐默认）

### 前置条件

1. 草稿位于 `novel/chapters/vol_NN/draft_chapter_NNN.txt`（或由命令行显式指定路径）。
2. 用户已通读该稿并明确同意升为正式第 `N` 章。
3. 如本章涉及明确的状态增量（新增已知事实、物品增减、地点转移、时间推进、人物近况、伏笔/里程碑更新、读者摘要与章末钩子），可写在同目录 `draft_chapter_NNN.state.json`（或通过 `--state-delta` 传入）。

### 执行命令

```bash
python3 scripts/orchestrator.py accept --draft
# 或指定草稿与状态增量文件
python3 scripts/orchestrator.py accept --draft novel/chapters/vol_01/draft_chapter_002.txt --state-delta novel/chapters/vol_01/draft_chapter_002.state.json
```

### 事务保证

1. 自动执行确定性红线检查（章号匹配、时代禁入词、越视角禁语、2500—8000 安全字数、近期无整段复用）。
2. 校验状态变更合法性（不引用未注册伏笔或未满足前置的里程碑）。
3. 备份 `current.json.bak`，同一原子事务写入 `chapter_NNN.txt`、`meta/chapter_NNN.md`、`current.json` 并更新 `memory_index.json`；任一步骤失败全部回滚。
4. 事务成功后自动清理已晋升的临时 `draft_chapter_NNN.txt` 与 `.state.json`。

## 方式二：兼容工作区审查工件晋升

若使用隔离工作区 `novel/work/chapter_NNN/attempt_MM/` 中的完整结构化工件，仍可执行 `python3 scripts/orchestrator.py accept` 或 `accept --candidate <K>`，脚本会重新核验对应工件指纹与静态检查后原子提升。
