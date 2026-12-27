# McmOps（「墨规」双层人机协同与知识蒸馏系统）

面向极限高压数学建模竞赛（**国赛 CUMCM / 美赛 MCM·ICM / 研赛 GMCM**）的离线知识蒸馏（Layer 1）+ 在线战时最小可行协同架构（Layer 2 MVA）。

---

[返回首页](../README.md) · [零基础例题](TUTORIAL.md) · [比赛使用说明](MANUAL.md)

## 技术文档

**调试命令从 [TUTORIAL.md](CLI_TUTORIAL.md) 开始，比赛中查 [MANUAL.md](CLI_MANUAL.md)。** 两份文档都直接使用仓库里的 Python 命令，无需安装插件。

| 你现在想做什么 | 打开哪份文档 |
| --- | --- |
| 亲手跑一次完整流程，从读题、求解到成文、复核和改稿 | [上手教程](CLI_TUTORIAL.md) |
| 续赛、查命令、分工、处理报错、选择 Word 或 LaTeX | [使用说明](CLI_MANUAL.md) |
| 让助手先建总纲，再从上次停下的位置继续 | [调用指南](../templates/contest-mva/WORKFLOW.md) · [总纲模板](../templates/contest-mva/OUTLINE.md) |
| 每解决一问就写进论文，明确需要哪些证据 | [分问写作规范](../templates/contest-mva/paper/WRITING.md) |
| 查比赛节奏与交卷清单 | [比赛操作手册](../templates/contest-mva/RUNBOOK.md) |
| 赛前整理新论文，人工审核候选知识 | [蒸馏流程](../.agents/skills/mcm-distill-pipeline/SKILL.md) |

新工程在仓库外创建，已有赛题从原目录运行 `status`。赛中使用该工程自己的总纲、状态锁和论文，不必再次蒸馏知识库。

## 当前工程进度（Phase 0 · 美赛 18 篇已闭合）

- **Layer 1 离线蒸馏资产库（`vault/`）**：已完成 **MCM/ICM A–F 全六题型 × 3 篇 = 18 篇 O 奖论文 + 6 份 COMAP 官方评审指南** 的全视觉直读与对抗去噪蒸馏（`74` 份文档 / `67` 张 220-DPI 精选原图 / `12` 个本地实测通过的 Python 组件 / `21` 条野路子 + `10` 条反面黑名单 / `449+` 全闭合双链）。
- **Batch 04（国赛 CUMCM 6 篇机动配额）**：已锁定预留（总盘硬上限 ≤ 24 篇），待补充国赛顶奖论文后随时执行增量蒸馏。
- **Layer 2 实战极简运行态（`templates/contest-mva/` + `scripts/mcmops.py` + `plugins/mcmops/`）**：可通过命令行在仓库外建立独立工程，自带绘图样式与工程检查。可选插件提供自然语言调用和 `[FROZEN]` 写保护护栏。

---

## 目录结构

```text
McmOps/
├── AGENTS.md                               # [蒸馏阶段] 工作区五条铁律
├── README.md                               # 本说明文档
├── docs/CLI_TUTORIAL.md                        # 从建工程到逐问成稿的可运行练习
├── docs/CLI_MANUAL.md                          # 调用、协作、命令与排错
├── docs/DESIGN.md                          # 顶层架构设计、配额策略与 ADR 演进记录
├── plugins/mcmops/                         # [Antigravity 本地插件] mcm-commander Skill + SessionStart/PreToolUse 护栏 Hook
├── templates/contest-mva/                  # [Layer 2] 战时极简运行态模板（AGENTS/RUNBOOK/paper/plot_style/check_contest）
├── scripts/
│   ├── mcmops.py                           # 统一零依赖 CLI（init/outline/status/search/list-snippets/pull/lock/review/reject/check）
│   ├── init_contest.py                     # 向后兼容包装（转发至 mcmops.py init）
│   └── verify_vault.py                     # 全库双链/图片/脚本一站式回归质检脚本
├── .agents/skills/mcm-distill-pipeline/    # 离线 Map-Reduce 蒸馏流水线 Skill（支持 --ocr）
├── distill/
│   ├── MANIFEST.md                         # 全谱系蒸馏进度总台账
│   └── raw/                                # 原始赛题与顶奖 PDF 投料区（Git 忽略大体积 PDF）
└── vault/                                  # Obsidian Vault 根目录（直接用 Obsidian 打开本目录）
    ├── 00_MOC_总览.md                      # 战时前 2h 冷启动与全景导航
    ├── 01_概念翻译字典.md                  # [11 概念] 模糊需求 -> 数学代理指标
    ├── 02_算法路由与失效边界表.md          # [42 规则] IF-THEN + FAILURE_MODE + 数学转化技巧
    ├── 03_视觉与代码组件库/                # [19卡 / 67图 / 12脚本] plotting/ & solvers/
    ├── 04_野路子破局点档案/                # [21破局卡 + 10反面黑名单]
    ├── 05_验证与写作弹药库.md              # [36条目 + 5终审门禁] 验证/耦合/摘要/Memo/防御话术
    ├── 90_蒸馏档案/                        # Map 解剖卡 (18) + Reduce 横向对撞报告 (7)
    └── 99_模板/                            # Obsidian 卡片规范模板
```

---

## 常用工作流指令

### 1. 本地指挥官插件与自然语言开赛（可选）

```powershell
# 校验并安装本地插件（侧边栏或命令行随时开关：agy plugin enable/disable mcmops）
agy plugin validate e:\McmOps\plugins\mcmops --strict
agy plugin install e:\McmOps\plugins\mcmops
```

安装后在任意目录直接对 AI 下达口令即可（非竞赛目录 Hook 自动静默，`LOCK.md` 目录自动显示战情并启用 `[FROZEN]` 写拦截）：
- **开赛**：“用 McmOps 开赛：美赛 A 题，4 问，建到 `e:\contests\2027_MCM_A`”
- **2h 查库**：“2h 到了，去 McmOps 查路由和避坑：<问题特征>”
- **推进冻结**：“把 `inset_zoom_recovery_timeseries` 拉到 q1” / “检查并冻结 Q1”
- **审稿与终审**：“进 Phase 3 魔鬼审稿” / “写美赛 Summary 并过一遍交卷门禁”

### 2. 统一命令行直调（无需插件）

> 严禁在 `e:\McmOps` 仓库内生成实战目录；请在独立路径（如 `e:\contests\`）初始化：

```powershell
# 按赛程分别执行。开赛前两小时独立破题，之后按需查库
python e:\McmOps\scripts\mcmops.py init --name 2027_MCM_B --mode mcm --tasks 5 --out e:\contests\2027_MCM_B --git-init
python e:\McmOps\scripts\mcmops.py search "量纲" --top 5
python e:\McmOps\scripts\mcmops.py lock q1 --state ACTIVE --dir e:\contests\2027_MCM_B
python e:\McmOps\scripts\mcmops.py pull potential_field_and_cliff_tradeoff --to e:\contests\2027_MCM_B --task q1
python e:\McmOps\scripts\mcmops.py status --dir e:\contests\2027_MCM_B
# Q1 真实结果写入 results/q1/metrics.json 并核对交接文件后
python e:\McmOps\scripts\mcmops.py lock q1 --state FROZEN --dir e:\contests\2027_MCM_B
# 逐问核实正文与实际结果后登记，此处以 Q1 为例
python e:\McmOps\scripts\mcmops.py review q1 --dir e:\contests\2027_MCM_B
# 其余各问完成冻结和正文核对后再运行终审
python e:\McmOps\scripts\mcmops.py check --final --strict --dir e:\contests\2027_MCM_B
```

- **使用铁律**：开赛 `0–2h` 纯人脑冷启动不翻库；`2h` 后再按需检索 `e:\McmOps\vault\`；所有决策锁交由 Agent 与 `mcmops.py lock/reject` 自动同步 `LOCK.md`。

### 3. 全库质检与后续国赛 CUMCM 增量蒸馏

```powershell
# 核验全库双链闭合、原图嵌入并实测跑通全部 12 个代码组件
python e:\McmOps\scripts\verify_vault.py --run-scripts
```

后续补充国赛 CUMCM 论文时，将 2 道题的原题和每题 3 篇顶奖 PDF 放入 `distill/raw/<年份>_CUMCM_<题号>/`，按 `.agents/skills/mcm-distill-pipeline/SKILL.md` 执行 Map–Reduce–Stage 3 增量合入，完成后复跑 `verify_vault.py --run-scripts` 即可。

---

在仓库根目录执行 `python -m unittest discover -s tests -v` 可在临时目录验证冻结、解冻、Hook 和交卷前检查。Hook 仅覆盖匹配的编辑调用，无法保证拦截 Shell 直接写文件。

## 附录：权威开源资料与优秀论文参考库

| 资源类别 | 权威来源 | 核心用途 |
| :--- | :--- | :--- |
| **国赛官方** | [全国大学生数学建模竞赛官网](https://www.mcm.edu.cn/) | 历年赛题、规则及官方优秀论文公示 |
| **国赛官方讲评** | [中国大学生在线 - 数学建模专题](https://dxs.moe.gov.cn/zx/hd/sxjm/) | 专家赛题讲评、高教社杯获奖名单与经验微课 |
| **美赛官方** | [COMAP MCM/ICM 官网](https://www.comap.com/contests/mcm-icm) | 赛题原件、规则及官方公布的 O 奖论文与评委评语 |
| **历年美赛开源库** | [GitHub: dick20/MCM-ICM](https://github.com/dick20/MCM-ICM) / [personqianduixue/Math_Model](https://github.com/personqianduixue/Math_Model) | 历年 O/M 奖对照论文、评阅要点与经典代码 |
| **高校国一复盘** | [中国社科院大学经济学院国一复盘](https://se.ucass.edu.cn/info/1035/2678.htm) | 三人分工时间节奏与 C 题切入实战复盘 |
