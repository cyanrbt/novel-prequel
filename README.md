<p align="center">
  <img src="docs/assets/readme-hero.png" alt="雾夜中的民国旧宅与油灯" width="100%">
</p>

# 《神秘复苏前传：张洞传》

以张洞为主角的非官方前传，以及一套由任意 Agent 驱动、以“五句脊柱规划 + 原味语流生成 + 真人精读把关 + Python 原子状态守护”为核心的极简长篇创作框架。

> 从一座封着疑棺的双桥镇旧祠堂开始，沿着鬼邮局、民国驭鬼者与七老留下的痕迹，写完一条从辛亥前后延伸至杨间时代的灵异时间线。

统一入口见 [通用 Agent 工作流](WORKFLOW.md)，完整管线与命令说明见 [创作引擎手册](init.md)，多故事包解耦结构见 [创作引擎与故事包](docs/project-packages.md)。

## 故事主线

故事从 1911 年前后的双桥镇开始。十七岁的张洞尚未拥有后来压制一代驭鬼者的力量；他先要从一套指定活人“守位”的家族旧规与诡异身份重演中保住亲人，再一步步走向大汉市与更广阔的民国灵异暗面，寻找不靠牺牲固定守位者的限制办法。

正文统一使用原著市名“大汉市”指代武汉三镇及后续城市空间，武昌、汉口、汉阳、江岸作为具体片区出现。

| 卷 | 预估章数 | 年代 | 主线出口 |
|---|---:|---:|---|
| 门外 | 55—70 | 1911—1914 | 从双桥镇凶险与守位旧规中活下来，主动去寻找不必牺牲守位者的办法 |
| 无主信 | 75—95 | 1914—1927 | 与罗文松从路线冲突走向有限合作，首次付出身体代价短暂压住一段灵异 |
| 不同的门 | 105—130 | 1928—1937 | 双桥旧木引起的错门事件串起核心人物，人皮纸成型，七人完成首次共同限制 |
| 无人守得住 | 90—115 | 1937—1945 | 固定封存在战争与大迁徙中失效，团队围绕代价分配发生分裂 |
| 留给后来人 | 75—100 | 1945—1953 | 拆分灾链留给后世可维护也可拒绝的有限节点 |
| 守到后来 | 45—65 | 1954年至杨间时代 | 随同伴陆续凋零独守古宅，经红门确认后来者终结灵异后走完终点 |

日常创作只认 [创作脊柱](novel/plots/spine.md)、[正向文风画像](novel/style/reference_voice_profile.md) 与 [当前状态](novel/state/current.json)；[全书剧情圣经](novel/plots/full_series_plot_bible.md) 和 [总架构](novel/plots/series_architecture.md) 仅作宏观背景备查，底层设定边界见 [创作规则全书](novel/rules/rulebook.md)。

## 创作管线

```mermaid
flowchart LR
    U["创作指令"] --> S["五句规划"]
    S --> D["一稿成文 (draft_chapter_NNN)"]
    D --> H["人工通读反馈"]
    H --> R["定向精修"]
    R --> P["accept --draft 原子晋升"]
```

- **轻装写作**：用透明大白话、高频显性逻辑复盘与极简静态违和直接写出抓人的章节草稿，存放在 `novel/chapters/vol_01/draft_chapter_NNN.txt`。
- **真人定夺**：好不好读由人说了算，草稿经用户点头后，通过 `accept --draft` 自动执行年代禁词、字数与连续性检查，并原子更新正式章节与 `current.json`。
- **隔离实验**：仓库另保留独立的 [文风盲选校准](workflows/style-calibration.md) 与 [场景生成机制实验](workflows/scene-generation-experiment.md)，可在需要时单独对比策略，不干扰正式连载。

## 快速开始

告诉当前 Agent：

```text
阅读 WORKFLOW.md，执行 status-check。
```

直接撰写或修订下一章草稿：

```text
阅读 WORKFLOW.md，执行 next-chapter。
```

### 确定性工具命令

```bash
python3 scripts/orchestrator.py status
python3 scripts/orchestrator.py preflight
python3 scripts/orchestrator.py workflow-check
# 显式选择其他故事包
python3 scripts/orchestrator.py --project <story/project.json> status
```

| 目的 | 命令 |
|---|---|
| 扫描草稿硬性红线 | `python3 scripts/orchestrator.py lint <draft.txt> --year 1911 --chapter 2` |
| 晋升已确认的当前章草稿 | `python3 scripts/orchestrator.py accept --draft` |
| 兼容晋升工作区指定候选 | `python3 scripts/orchestrator.py accept --candidate 2` |
| 生成无空行连续合订本 | `python3 scripts/orchestrator.py merge` |
| 验证场景机制实验输入 | `python3 scripts/orchestrator.py scene-experiment validate --packet <scene_packet.json>` |

规划、写作与修改均由当前 Agent 执行；Python 工具仅负责确定性红线检查与原子事务落盘，仓库内不包含任何模型调用器或 CLI 启动后端。

## 核心目录

- [第一卷章节目录](novel/chapters/vol_01/)
- [连续阅读合订本](novel/full_novel.txt)
- [张洞人物卡](novel/characters/protagonist.md)
- [剧情脊柱与事件卡](novel/plots/)
- [六卷时间线](novel/timeline.md)
- [伏笔追踪备忘](novel/foreshadow_tracker.md)
- [旧连续性归档](novel/archive/)

## 项目说明

本项目是非官方、非商业的同人创作与长篇写作框架实践。原作及相关权利归各自权利人所有。公开仓库不分发原著全文或大段原文摘录。
