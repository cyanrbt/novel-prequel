# 下一章工作流

正式正文只在用户读完草稿并明确认可后晋升。不再运行冗长的多轮评分、盲读打分与逐句引文审计。

## 前置条件

先执行 [`status-check.md`](status-check.md)（或运行 `python3 scripts/orchestrator.py status`），确认正式章号连续、`current.json` 状态可正常解析即可动笔。

## 四步闭环

1. **五句规划**
   - 读取 [`novel/plots/spine.md`](../novel/plots/spine.md)、[`novel/state/current.json`](../novel/state/current.json) 和上一章正式正文。
   - 按 [`agents/planner.md`](../agents/planner.md) 只列五句话：
     1. 张洞这章要什么；
     2. 他误会了什么；
     3. 谁在按自己的理由行动；
     4. 什么结果不许出现；
     5. 章末读者必须惦记哪个活人（或哪处失控危机）。
2. **一稿成文**
   - 按 [`agents/writer.md`](../agents/writer.md)、[`novel/style/reference_voice_profile.md`](../novel/style/reference_voice_profile.md) 与 [`novel/style/user_taste_contract.json`](../novel/style/user_taste_contract.json) 直接写出一章流畅、有显性推演与静态惊悚感的正文（目标 3200—5000 字）。
   - 草稿保存为 `novel/chapters/vol_NN/draft_chapter_NNN.txt`（可选同步准备轻量状态变更文件 `draft_chapter_NNN.state.json`），不直接写入正式章节号。
3. **人读反馈**
   - 展示草稿请用户直接通读，按实际阅读体感指出哪里出戏、哪里拖沓、哪里够味。
   - 用户明确点头之前，不修改 `current.json`，不晋升正式章节。
4. **定向修订与一键晋升**
   - 按用户意见精准改好草稿；
   - 用户确认可入库后，按 [`accept-candidate.md`](accept-candidate.md) 运行 `python3 scripts/orchestrator.py accept --draft`，完成确定性红线检查并原子写入正式章节、元数据与最新状态。

## 硬失败底线

年代禁词或未解锁能力越权；上帝视角切镜或叙述者提前宣判终极规则；篡改已晋级章节确立的核心事实；连续两章原地踏步重复同一套门缝扯皮。除此之外，一切以真人阅读的惊悚沉浸感与追读欲为准。
