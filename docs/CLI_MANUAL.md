# McmOps 技术手册 · 仓库版 1.0.1

[首页](../README.md) · [从零跑通一问](CLI_TUTORIAL.md) · [调用指南](../templates/contest-mva/WORKFLOW.md) · [分问写作规范](../templates/contest-mva/paper/WRITING.md)

**第一次使用请先看 [CLI_TUTORIAL.md](CLI_TUTORIAL.md)。** 本页适合比赛中查命令、接手续赛、判断一问是否已经完成。以下以 Windows PowerShell 和仓库中的 Python CLI 为准，无需安装插件。

## 1. 选择入口

| 当前情况 | 第一步 | 后续动作 |
| --- | --- | --- |
| 新题，尚无工程 | 仓库外执行一次 `init` | 放好原题和附件，独立读题后建立分析总纲 |
| 队友已有工程，或换了会话 | 打开原目录，读 `OUTLINE.md` 并执行 `status` | 核实上次的下一步，不重复初始化 |
| 已经算完一问 | 查结果、验证和交接数据，再冻结 | 当轮成文，逐项核对后登记 `review` |
| 收到改稿或重算结果 | 看 `status` 的待复核提示 | 按影响范围更新相关章节、摘要和附信 |
| 旧工程缺文档 | 运行 `outline --init` | 只补缺失文档，保留现有稿件与总纲 |
| 只想整理优秀论文 | 查 [原始材料规范](../distill/raw/README.md) 和 [蒸馏流程](../.agents/skills/mcm-distill-pipeline/SKILL.md) | 原题和同题论文经过单篇分析、同题对照、人工复核后再入库 |

### 新建工程

将目录、题名和问数换成自己的值。`mcm` 对应美赛 MCM/ICM，`cumcm` 对应国赛。`--tasks` 支持 1–8，默认 4。可选的 `--git-init` 需要 Git。

```powershell
$Cli = 'E:\McmOps\scripts\mcmops.py'
$Contest = 'E:\contests\Practice_C'
python $Cli init --name Practice_C --mode mcm --tasks 3 --out $Contest
if ($LASTEXITCODE -ne 0) { throw '请先处理初始化错误' }
Set-Location -LiteralPath $Contest
python $Cli status
```

### 续赛或接手旧工程

```powershell
$Cli = 'E:\McmOps\scripts\mcmops.py'
Set-Location -LiteralPath 'E:\contests\Practice_C'
python $Cli status
python $Cli outline
```

缺少总纲、调用指南或写作规范时，执行 `python $Cli outline --init`。它只补缺失的三份文档，不改已有总纲、主稿、检查脚本或章节。旧总纲每问需保留 `### Q1 · 任务名称` 这样的标题和单独一行 `- 写作进度：待写`。若缺少 `LOCK.md`，先找回原文件，以免丢失团队决策。

## 2. 调用流程和团队分工

```mermaid
flowchart TD
    A[打开赛题目录] --> B{总纲已有分析吗}
    B -->|首次| C[读原题和附件，填写总纲]
    B -->|续赛| D[核对当前状态与上次记录]
    C --> E[选择下一项可执行任务]
    D --> E
    E --> F[求解并检查结果]
    F --> G{冻结成功吗}
    G -->|否| F
    G -->|是| H[撰写本问并核对证据]
    H --> I[登记核对并回填总纲]
    I --> J{还有未完成项吗}
    J -->|有| E
    J -->|无| K[全文终审和人工检查]
```

- **团队**确定假设、主备路线和交付标准。项目约定前两小时独立破题，之后按需查库。CLI 不负责计时。
- **全局会话**维护总纲和状态锁，检查跨问接口及全文一致性。暂停前写清当前目标、下一步和阻塞。
- **分问会话**只处理本问，读取必要的上游交接数据，交回产物路径、验证结果和下游影响。
- **论文负责人**在每问冻结后写正文并核对。单人按图中顺序推进。多人可以让论文手写 Q1，求解组同时做 Q2。

### 不装插件，怎样交给助手

让有文件访问能力的助手打开赛题工程，第一次可直接发送下面这段，并替换实际路径。

> 在 E:\contests\Practice_C 工作，使用 E:\McmOps\scripts\mcmops.py。先读 AGENTS.md、LOCK.md、WORKFLOW.md 和 OUTLINE.md，再运行 status。根据原题和附件核对总纲，说明本轮任务、依据和验收条件。按我指定的范围推进，每完成一项就更新总纲。未经核对不要登记 review。

| 意图 | 接着说 |
| --- | --- |
| 先规划 | “独立破题已结束。先写三问的依赖、主备路线和验证方式，暂不编码。” |
| 继续推进 | “按总纲继续。每解决一问，当轮写出对应正文并核对，遇到需要团队拍板的问题再停。” |
| 只做一问 | “只做 Q2。读取上游 CSV，交回指标、图、验证结果和论文落点。” |
| 补写论文 | “Q1 已冻结。按 paper/WRITING.md 把结果写进主稿，核对原题、图和数据后再登记。” |
| 看进度 | “只读检查进展，列出待复核项和下一步，不改文件。” |
| 交卷前 | “对照总纲逐项找证据，指出计算硬伤与表述缺口，检查交付物。” |

CLI 负责建目录、读取文件、更新状态和执行检查。题意理解、算法选择、写作和证据核对由团队或助手完成。

## 3. 文件分工

以下路径相对于**赛题根目录**，实际工作时编辑赛题副本。

| 文件或目录 | 用途 |
| --- | --- |
| `AGENTS.md`、`WORKFLOW.md` | 每次会话开始时读，明确操作边界和接续步骤 |
| `RUNBOOK.md` | 查时间安排、协同分工、止损和交卷清单 |
| `OUTLINE.md` | 记录全题目标、执行顺序、验收标准、论文位置与下一步 |
| `LOCK.md` | 记录已定路线、分问状态、依赖、截止时间和驳回原因 |
| `data/raw/`、`data/processed/` | 分别保留原题与原始附件、清洗后的数据 |
| `src/q1/`、`src/plot_style.py` | 本问代码和公共绘图样式。跨问通过交接数据协作 |
| `results/q1/metrics.json` | 正文、摘要、图表中的计算数值要能追到这里 |
| `results/q1/handoff_q1_to_q2.csv` | Q1 给 Q2 的数据，列名、单位和时间口径写进锁文件 |
| `paper/WRITING.md` | 每问成文前读，检查数学动机、求解、证据、局限与下游用途 |
| `paper/main.tex`、`paper/sections/q1.tex` | LaTeX 主稿与分问正文。新建工程按题号自动引入章节 |

**出现冲突时**，题意以原题为准，已拍板路线以锁文件为准，数值以真实运行结果为准。总纲顶部记录的是计划，可能落后于当前文件，先核实再更新。

## 4. 十条命令速查

以下示例默认已设置 `$Cli`，当前目录是赛题根目录。按需选用，不必按表格顺序执行。

| 命令 | 用途与注意事项 |
| --- | --- |
| `python $Cli init --name Demo --mode cumcm --tasks 2 --out E:\contests\Demo` | 新建工程。已有目标文件冲突时停止 |
| `python $Cli status --format json` | 查看每问的 `state`、`paper_state`、`review`、`next_action`。省略格式参数可看中文摘要 |
| `python $Cli outline` | 查看总纲，加 `--init` 可补缺失文档 |
| `python $Cli search "量纲" --scope routes --top 5` | 按问题特征搜库。还可选 `concepts`、`visuals`、`outliers`、`blacklist`、`writing`、`snippets`、`all` |
| `python $Cli list-snippets` | 列出可复用的绘图和求解脚本 |
| `python $Cli pull three_r_stability_and_envelope --to . --task q1` | 复制模板。省略 `--task` 时普通组件进入 `src/lib_snippets/`。不覆盖同名文件 |
| `python $Cli lock q1 --state ACTIVE --note '主线与备选说明'` | 更新状态和可选备注，保留止损时间。冻结用 `FROZEN` |
| `python $Cli reject --note '方案及驳回理由'` | 把驳回原因记入锁文件，避免重复讨论 |
| `python $Cli review q1` | 登记已完成的正文核对，不能替代阅读正文 |
| `python $Cli check --final --strict` | 检查全题冻结、正文、核对记录及工程问题。加 `--json` 可查看结构化结果 |

参数详情可用 `python $Cli --help` 或 `python $Cli lock --help`。在赛题目录之外执行 `status`、`outline`、`lock`、`reject`、`review`、`check` 时，用 `--dir` 指定实际工程。

## 5. 怎样判断一问真正完成

### 计算阶段

通常按 `PENDING → ACTIVE → FROZEN` 推进。需要单独记录已定方案时可以用 `LOCKED`，`OPEN` 也可用作开放状态。明确驳回某方案用 `reject`。

以下是 [上手练习](CLI_TUTORIAL.md) 的 `results/q1/metrics.json` 示例。实际赛题由求解脚本生成。

```json
{
  "task": "q1",
  "is_mock": false,
  "capacity": 18,
  "covered_days": 5,
  "days_at_one_less": 4,
  "shortage": 2,
  "full_capacity": 20
}
```

- `task` 与目录相符。至少包含一个真实数值，布尔值不计，不能含 NaN 或 Inf。
- 联调时写 `"is_mock": true`。正式冻结前重新计算并替换相关 CSV、图表和指标，不能只改标记。
- `check` 用于日常排错。`--strict` 把警告视为失败。冻结时按目标状态检查整个工程，其他问的严重问题也可能阻止冻结。
- 有 Python 脚本却没有本问 PNG 或 PDF 时会出现警告，严格终审会失败。优先补充能解释结果的图，切勿放空文件凑数。
- `FROZEN` 能阻止 CLI 向该问拉取模板。普通编辑器和 Shell 仍然可以写文件。

### 论文阶段

本问正文要回答**问了什么、为什么这样建模、如何求解、结果是什么、用什么证据验证、结论适用到哪里**。详见 [WRITING.md](../templates/contest-mva/paper/WRITING.md)。

| 载体 | 文件约定 | 如何核对 |
| --- | --- | --- |
| LaTeX | 主文件 `paper/main.tex`，新工程按问引入 `sections/qX.tex` | 检查器识别模板中的直接引用。终稿仍要编译、检查实际排版 |
| Word | 总纲单独一行写 `- 论文载体：Word`。在 `paper/` 放一份可读的 `.docx`，多份时使用 `main.docx` | 程序检查主稿中有文字。人工逐问确认是否已并入，改动整稿后各问均需复核 |
| 旧版单文件 LaTeX | 沿用 `paper/main.tex` | 逐问人工定位章节。核对记录关联整份主稿，改稿后需重新核对 |

不要复制别问的核对标记。`review` 将已完成的核对与当前稿件和结果关联起来，内容变化后旧记录失效。程序无法证明推导正确、数据来源可信或引用完整。

## 6. 冻结之后需要修改

**只改文字**　直接修改对应章节。看 `status`，复核受影响的结论后重新登记。无须解冻计算。

**需要重算**　先确认影响范围，再按下面的步骤操作。

1. 核对 `LOCK.md` 第 1 节。默认串行关系仅为示例。保留真实的 `Q1 -> Q2` 等依赖，删除与题目无关的示例连线。程序据此识别直接与间接下游。
2. 执行 `python $Cli lock q1 --state ACTIVE`。本问与受影响的下游已核对章节会变为待复核。
3. 更新代码、指标、图表和交接数据。如果 Q2 需要重算，单独解冻 Q2。系统不会替你重跑下游模型。
4. 重新检查并冻结。更新受影响的正文、摘要和附信，逐问核对登记。
5. 运行 `python $Cli check --final --strict`。结果文件若被直接修改，即使没有先解冻，`status` 仍会比较当前内容和核对记录。

## 7. 常见提示怎么处理

| 提示或现象 | 建议排查顺序 |
| --- | --- |
| `INIT_REJECTED`、`Existing file preserved` | 核对目录。已有赛题用 `status`，模板冲突时另建练习工程比较差异。`--force` 不会覆盖旧文件 |
| `Missing LOCK.md` | 确认当前目录或 `--dir` 是否指向赛题根目录 |
| `FREEZE_REJECTED` | 从第一条 P0 开始检查。常见原因有指标缺失、任务编号不符、Mock、跨问导入或图表路径错误 |
| `REVIEW_REJECTED` | 确认本问冻结，再检查主稿、引用图和总纲的 `### Q1` 与写作进度行 |
| `empty`、`placeholder`、`unlinked` | 分别检查章节是否只有标题、是否残留占位文字、主稿是否引入本问 |
| `word_missing`、`word_invalid` | 检查 .docx 的路径、数量和可读性。Markdown 草稿还需合并到实际主稿 |
| `CHECK_CONTEST_FAILED` | 执行 `python $Cli check --final --strict --json`，查看 `p0`、`warnings` 和各问 `review` |
| 改了上游后多问待复核 | 核对真实依赖和交接数据，逐项确认受影响内容，不要删除标记规避检查 |

**交卷前最后一步**　逐条对照原题，检查每项交付物、图表编号、引用、身份信息、AI 使用披露要求及最终 PDF。工程检查不负责提交论文，也不会生成提交回执。
