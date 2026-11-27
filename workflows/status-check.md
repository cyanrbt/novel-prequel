# 只读状态检查

## 目的

快速判断当前故事包是否可以安全进入下一章起草或草稿晋升。本工作流只读取，不生成正文、不修改任何正式文件。

## 步骤

1. 运行 `python3 scripts/orchestrator.py status` 与 `python3 scripts/orchestrator.py preflight`（无 Python 环境时，手工读取根目录 `project.json`、`novel/state/current.json` 与 `novel/chapters/`）。
2. 核对 `chapters_dir` 中的正式章节是否从第 1 章连续到 `last_chapter`，且正式章节正文未被意外损坏（与记录的 `draft_sha256` 一致）。
3. 确认 `canon_registry.json`、`arc_registry.json`、`foreshadow_registry.json`、`spine.md`、`reference_voice_profile.md` 和 `user_taste_contract.json` 存在且可解析。
4. 检查当前卷目录下是否已有待审读的 `draft_chapter_NNN.txt`。

## 输出

简明报告以下三项：

- 当前状态（`READY` 或 `BLOCKED`）；
- 当前进度（已完成到第几章、是否存在待审草稿 `draft_chapter_NNN.txt`、文风画像状态）；
- 可立即执行的下一步（写下一章草稿、请用户审读现有草稿，或运行 `accept --draft` 晋升）。
