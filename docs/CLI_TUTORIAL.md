# McmOps 命令行练习 · 从读题到写完第一问

[返回首页](../README.md) · [使用说明与故障排查](CLI_MANUAL.md) · [分问写作规范](../templates/contest-mva/paper/WRITING.md)

**练习目标**　用一道能手算的小题，走完建工程、写总纲、求解、冻结、写论文、核对与终审。最后模拟一次改稿，看看换会话后如何接着做。

本教程使用仓库版 CLI。只需 Windows PowerShell 和 Python，出图示例另需 Matplotlib。无需安装插件，也无需联网。下文的“交给助手”是可复制的提示词，适用于能读取赛题目录和仓库的编程助手。纯命令行用户可跳过提示词，按下方步骤自行操作。

## 1. 新建一个不会碰到正式赛题的练习目录

以下命令在**同一个 PowerShell 窗口**依次执行。如果仓库不在 E 盘，只改第一行。

```powershell
$Repo = 'E:\McmOps'
$Cli = Join-Path $Repo 'scripts\mcmops.py'
$Lab = Join-Path $env:TEMP ('McmOps-Demo-' + [guid]::NewGuid().ToString('N'))
python --version
python -c "import matplotlib; print(matplotlib.__version__)"
python $Cli init --name DailyCapacity --mode mcm --tasks 1 --out $Lab
if ($LASTEXITCODE -ne 0) { throw '初始化失败，请先查看报错' }
Set-Location -LiteralPath $Lab
Get-Location
python $Cli status
```

记下 `Get-Location` 打印的路径，用编辑器打开这个目录。预期看到 `INIT_CONTEST_OK`、`Q1 [PENDING]` 和一份空白的 `OUTLINE.md`。如果 Matplotlib 导入失败，先切换到已备好该库的 Python 环境再运行第 3 步。

**正式比赛怎么换？** 把 `$Lab` 改成仓库外的新目录，把 `--tasks 1` 改为实际问数。国赛用 `--mode cumcm`，美赛用 `--mode mcm`。原题和附件放在 `data/raw/`。项目约定开赛前两小时由团队独立破题。下面是独立练习，直接从团队已有思路的阶段开始。

## 2. 先写总纲，暂时不求解

> **练习题**　某站点六天的需求量依次为 12、16、14、18、20、16 件。每天配置相同的整数产能，当天不足的需求不顺延。至少要有五天完全满足需求。最低日产能是多少？六天总缺口是多少？若要求六天全部满足，结论如何变化？

**交给助手**　把上面的题目和下面这段话一起发送。请将路径换成第 1 步打印的实际目录。

> 在这次练习的赛题目录工作。请先读 AGENTS.md、WORKFLOW.md、LOCK.md、OUTLINE.md，再运行仓库中的 scripts/mcmops.py status。根据题目填写总纲，写清约束、基线、验收方法、预期图表和本问论文位置。只做分析，暂不写代码。

**自己动手**　在赛题目录的 `OUTLINE.md` 对应位置填写下面的内容。保留原有 `### Q1` 标题前缀和 `- 写作进度：` 这一行，核对命令靠它们找到本问。

| 写入位置 | 本例填写内容 |
| --- | --- |
| 当前目标 | 找出至少覆盖五天的最低整数日产能 |
| 下一步 | Q1 将需求升序排列，检验候选值及其减一后的覆盖天数 |
| 阻塞 | 无。需求按件计，每天独立 |
| Q1 模型与基线 | 容量为 \(c\)，覆盖天数为 \(\sum_i \mathbf{1}(d_i\le c)\)。用覆盖全部六天的方案作对照 |
| Q1 验收条件 | 候选值至少覆盖五天，减一后不足五天。逐日正缺口相加应等于总缺口 |
| Q1 预期交付 | 一张需求与产能对比图、一段最小性证明、一段全覆盖情景分析 |

```powershell
python $Cli outline
python $Cli lock q1 --state ACTIVE --note '按需求排序求最低容量，用相邻整数验证最小性'
```

这里把思考过程写进总纲，把已决定采用的路线写进 `LOCK.md`。若由助手执行了同一步，先运行 `status` 核实，避免重复操作。

## 3. 求解并画图

**交给助手**

> 按总纲完成 Q1。保存可复现脚本，用项目的 plot_style 出图，输出带 task 的指标文件。验证最小性，解释六天全覆盖的代价。先让我核对结果，再冻结。

**自己动手**　将以下内容保存为练习目录中的 `src/q1/solve.py`。只在本次练习中使用这组六天数据。

```python
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.plot_style import apply_style, save_fig

demand = [12, 16, 14, 18, 20, 16]
required = 5
capacity = sorted(demand)[required - 1]
covered = sum(d <= capacity for d in demand)
below = sum(d <= capacity - 1 for d in demand)
shortage = sum(max(0, d - capacity) for d in demand)
assert below < required <= covered

out = Path("results/q1")
metrics = {
    "task": "q1", "is_mock": False, "capacity": capacity,
    "covered_days": covered, "days_at_one_less": below,
    "shortage": shortage, "full_capacity": max(demand),
}
out.joinpath("metrics.json").write_text(
    json.dumps(metrics, indent=2), encoding="utf-8"
)

apply_style()
fig, ax = plt.subplots(figsize=(6, 3))
ax.bar(range(1, 7), demand, label="Daily demand")
ax.axhline(capacity, color="#D55E00", linestyle="--", label="Selected capacity")
ax.set(xlabel="Day", ylabel="Units per day", ylim=(0, 26))
ax.legend(ncol=2)
save_fig(fig, out / "demand")
plt.close(fig)
```

在**练习根目录**以模块方式执行，Python 才能找到 `src.plot_style`。

```powershell
python -m src.q1.solve
Get-Content .\results\q1\metrics.json
Get-ChildItem .\results\q1
python $Cli check
```

打开 `results/q1/demand.png`。图中只有第 5 天的柱子超过水平线。逐项核对下面的结果。

| 指标键 | 期望值 | 怎么手算 |
| --- | ---: | --- |
| `capacity` | 18 | 排序后第 5 个数是 18 |
| `covered_days` | 5 | 只有需求为 20 的那天超出产能 |
| `days_at_one_less` | 4 | 17 件只能覆盖 12、14、16、16 |
| `shortage` | 2 | 第 5 天缺 2 件，其余天没有缺口 |
| `full_capacity` | 20 | 要覆盖全部六天，容量至少等于最大需求 |

确认无误后执行冻结。若指标不一致，先查输入和代码。

```powershell
python $Cli lock q1 --state FROZEN
python $Cli status
```

现在应同时看到 `FROZEN` 和“正文待写”。**冻结确认的是本轮计算。接下来就写这一问，不必等其他问算完。**

## 4. 将结果写成论文

**交给助手**

> 读取 paper/WRITING.md、Q1 总纲、脚本、指标和已生成的图。用英文写进 paper/sections/q1.tex。解释为什么容量不能再减一，给出全覆盖的代价和数据局限。把图表与指标键回填到总纲。先不执行 review。

**自己动手**　以下两段只替换本次新建的练习文件。正式赛题应保留团队的模板和既有稿件。

将 `paper/sections/q1.tex` 写成如下内容。

```latex
\subsection{Minimum capacity for five days of service}
Let \(d_i\) denote demand on day \(i\). A constant integer capacity
\(c\) covers a day if \(d_i\le c\). Unmet demand does not carry over.
The smallest capacity covering five days is the fifth smallest
observation, 18 units per day. At 17 units only four days are covered,
so no smaller integer capacity can meet the target.

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.82\linewidth]{../results/q1/demand.pdf}
  \caption{Observed daily demand and the five-day capacity threshold.}
  \label{fig:q1-demand}
\end{figure}

Figure~\ref{fig:q1-demand} shows that only day 5 exceeds capacity.
The total shortfall is \(\sum_i \max(0,d_i-c)=2\) units.
Covering all six days requires 20 units per day, two more than the
five-day plan. These six observations do not establish a future
service probability.
```

将 `paper/main.tex` 换成练习用的短主稿。保留 `\input`，否则正文无法进入主稿。

```latex
\documentclass{article}
\usepackage{graphicx}
\begin{document}
\section{Daily capacity planning}
\input{sections/q1}
\end{document}
```

对照原题检查正文。第 1 段回答最低产能并证明最小性，第 2 段解释缺口、对照方案和外推限制。在 `OUTLINE.md` 的 Q1 下记下章节路径、`fig:q1-demand` 和对应指标键。更新顶部“下一步”为“逐项核对 Q1 正文与图表，再登记复核”。

## 5. 核对后登记，运行终审

先看一次没有登记时的检查结果。这一步预期失败，应该提示 Q1 正文待核对。

```powershell
python $Cli check --final --strict
```

只有在你或负责该问的助手已读过正文、看过图，并确认单位、数值、公式及限制条件吻合后，才执行以下命令。

```powershell
python $Cli review q1
python $Cli status
python $Cli check --final --strict
```

应看到 `REVIEW_RECORDED Q1`、`正文=已核对` 和 `CHECK_CONTEST_PASSED`。全局会话还要把总纲顶部的“下一步”改为“编译并检查最终 PDF”。CLI 不会替你改写这句计划。

**本次练习至此完成。** 严格检查只验证工程条件。正式稿还需在 `paper/` 下编译 `main.tex` 或导出 Word，检查实际 PDF 的分页、图表、公式、附件和赛事要求。

## 6. 练习一次中断与恢复

在 `paper/sections/q1.tex` 的结尾加一句 `The capacity is fixed across days.`，保存后运行下面两条命令。

```powershell
python $Cli status
python $Cli check --final --strict
```

现在 Q1 仍是 `FROZEN`，但正文变为“待复核”。这是因为登记时的正文已发生变化。核实新增句子符合题目，重新执行第 5 步的登记与终审。若变化来自模型或数据，按 [使用说明](CLI_MANUAL.md) 的重算流程处理。

**换会话时可直接发送**

> 继续这个赛题。先读 WORKFLOW.md、LOCK.md 与 OUTLINE.md，运行 status。核实上次的下一步是否仍可执行，优先处理待复核章节。不要重建工程。完成一项后回填证据、阻塞和下一步。

如果重新打开了 PowerShell，先恢复 `$Cli = 'E:\McmOps\scripts\mcmops.py'`，再用 `Set-Location -LiteralPath '第 1 步记录的实际路径'` 回到原目录。临时目录可能被系统清理，正式赛题请放在持久目录。
