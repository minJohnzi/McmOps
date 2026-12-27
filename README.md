# 墨规 McmOps

[代码与模板 · MIT](LICENSE)　[原创文档与知识库 · CC BY 4.0](LICENSE-DOCS)　[第三方素材声明](THIRD_PARTY_NOTICES.md)

**面向数学建模竞赛的团队协作工具和方法库。** 用一份总纲安排各问的顺序，把计算结果、图表和论文段落放在一起核对。换人或换会话时，队友能查到哪些结论已经验证、哪些地方还要改。

[五种使用方式](#五种使用方式) · [通用上手教程](docs/TUTORIAL.md) · [比赛使用手册](docs/MANUAL.md) · [命令行手册](docs/CLI_MANUAL.md) · [知识库总览](vault/00_MOC_总览.md) · [项目设计](docs/DESIGN.md)

![比赛工作流。先读题列总纲，逐问求解、验证并冻结结果，再写入论文并核对。有未完成的任务就回到求解，全部完成后检查最终稿和附件。](docs/images/contest-workflow.svg)

[查看详细工作流图](#跟着流程做题)

## 五种使用方式

**第一次使用，推荐 [Agent 工作区](#agent-工作区)。** 打开赛题目录就能让 AI 助手读取进度、处理文件，无需安装扩展。**经常换题或换会话，推荐再加上 [Skill 技能](#skill-技能)。** 工作区保存本题的材料和进度，Skill 让助手重复使用同一套操作流程。两者可以一起用。

| 方式 | 适用场景 | 需要准备 |
| --- | --- | --- |
| **[Agent 工作区](#agent-工作区) · 推荐** | 在赛题目录里读题、写代码、改论文，或接手队友的工作 | 能读写文件和执行命令的 AI 助手、Python |
| **[Skill 技能](#skill-技能) · 推荐** | 按技能名调用开赛、分问写作或赛前论文整理流程 | 支持本地技能的助手、完整技能目录、Python |
| [Plugin 插件](#plugin-插件) | 在 Antigravity 新会话中加载进度，并限制对已冻结代码的编辑 | Antigravity、`agy` 命令、Python |
| [CLI 命令行](#cli-命令行) | 自己建工程、查进度、搜索知识库、执行交卷前检查 | Python，本文命令使用 PowerShell |
| [Obsidian 知识库](#obsidian-知识库) | 离线查方法、图表、代码和验证思路 | Obsidian 或 Markdown 阅读器 |

> **赛前准备**　将完整的 McmOps 仓库保存在本地。**仓库目录**提供工具和知识库，**赛题目录**保存本次比赛的数据、代码与论文。使用 AI 前先核对当届赛事的使用和披露要求，只分享允许提供的材料。墨规建议开赛后的头两小时由团队独立读题、讨论并记录思路，之后再按需查库。

### Agent 工作区

把赛题文件夹作为 AI 助手的工作区，助手就可以根据实际文件接着做。新建和接手只需选一条路径。

**新建赛题。** 先让助手打开 McmOps 仓库，确认它能运行 Python，并能在你指定的仓库外目录创建文件。替换方括号里的内容后发送下面这段话。赛制填 `mcm`（美赛 MCM/ICM）或 `cumcm`（国赛）。

> 使用当前仓库的 `scripts/mcmops.py` 新建赛题工程。项目名为 [名称]，赛制为 [赛制]，共 [问数] 问，保存到 [仓库外的新目录完整路径]。如果已有工程，先报告现状，不要重复初始化。建好后运行 `status`，告诉我工程路径、各问状态和原始附件放在哪里。暂不分析赛题。

看到 `INIT_CONTEST_OK` 后，**切换到新建的赛题目录**，把原题和附件放入 `data/raw/`。如果助手只能访问当前工作区，可以先[用命令行建好工程](#新建工程)，再让助手打开它。

**接手或继续。** 直接打开含有 `LOCK.md` 和 `OUTLINE.md` 的原赛题目录。把下面的路径换成 McmOps 仓库的实际位置，确保助手可以读取并运行其中的脚本。

> 先读当前目录的 `AGENTS.md`、`WORKFLOW.md`、`LOCK.md` 和 `OUTLINE.md`。用 [McmOps 仓库完整路径] 下的 `scripts/mcmops.py` 运行 `status --dir .`。只读核对每问的计算状态、正文进度和实际结果，指出缺失项和下一步。不要重建工程。

**如何确认接手成功？** 对照 `LOCK.md` 检查问数和状态，再看助手能否指出总纲里的下一步、相关文件及待复核项。确认后，按当前进度选择一句继续。

| 当前进度 | 可以直接发给助手 |
| --- | --- |
| 团队已独立读题，还没写总纲 | 根据原题、附件和团队思路填写总纲，列出各问依赖、验收条件和论文位置，先不计算。 |
| 已经确定方案 | 按总纲推进下一项，保存可复算的结果和图表，列出验证依据，等我核对后再冻结。 |
| 计算已冻结，正文待写 | 按写作规范把本问写入主稿，逐项对照数据和图表，列出需要队友确认的地方。 |
| 准备暂停 | 更新总纲顶部的当前目标、下一步和阻塞项，写清哪些文件已经可以交接。 |

### Skill 技能

Skill 是助手可以按需加载的一组操作说明。先按目的选技能，比赛时只需使用 `mcm-commander`。

| 技能 | 什么时候用 | 仓库中的完整目录 |
| --- | --- | --- |
| **[`mcm-commander`](plugins/mcmops/skills/mcm-commander/SKILL.md)** | 开赛、建立总纲、推进分问、写作和审稿 | [`plugins/mcmops/skills/mcm-commander/`](plugins/mcmops/skills/mcm-commander/) |
| [`mcm-distill-pipeline`](.agents/skills/mcm-distill-pipeline/SKILL.md) | 赛前分析优秀论文、对比同题解法、整理待审知识 | [`.agents/skills/mcm-distill-pipeline/`](.agents/skills/mcm-distill-pipeline/) |

1. **加载完整目录。** 在助手的技能管理界面导入上表对应的文件夹，保留 `SKILL.md`、`references/` 及目录内的其他文件。若客户端从项目的 `.agents/skills/` 发现技能，可将整个 `mcm-commander/` 文件夹复制到赛题目录的 `.agents/skills/` 下。已通过插件加载同名技能时，跳过复制。
2. **检查是否可用。** 在目标工作区刷新技能列表或新开会话，确认列表里出现所选技能名。比赛技能位于插件目录，只打开 McmOps 根目录时，助手可能只发现赛前整理技能。
3. **告诉助手工具在哪里。** 保留完整仓库和可用的 Python 环境。比赛技能说明中的默认仓库路径是 `E:\McmOps`。若仓库放在别处，调用时提供实际路径，先确认助手能在仓库根目录运行 `python scripts/mcmops.py --help`。

**比赛中调用。** 在赛题目录打开会话，从技能列表选择 `mcm-commander`，或在支持按名称调用的客户端发送下面这段话。

> 使用 `mcm-commander`。McmOps 仓库在 [仓库完整路径]。先读取本题总纲和状态，报告当前任务、验证依据和下一步，暂不修改文件。

核对助手是否读到了本题的实际进度。需要新建工程时，选中技能后直接使用上方的[新建赛题指令](#agent-工作区)。如果客户端找不到技能，可以继续使用 Agent 工作区的操作步骤。

**赛前整理资料。** 在 McmOps 仓库中按[材料说明](distill/raw/README.md)放好原题和论文，选择 `mcm-distill-pipeline`，先让助手检查材料是否齐全并列出待处理项。正式入库前仍需人工确认和视觉复核。

### Plugin 插件

使用 Antigravity 时，可以通过插件一起加载比赛技能、会话进度提示和冻结保护。在仓库根目录打开 PowerShell，先校验插件，再查看本机安装状态。

```powershell
agy plugin validate .\plugins\mcmops --strict
agy plugin list
```

校验通过且列表中没有 `mcmops` 时，运行下面的安装命令。已有安装时，先将列表中的版本与 [`plugin.json`](plugins/mcmops/plugin.json) 对照。若只需启用已有插件，运行 `agy plugin enable mcmops`。

```powershell
agy plugin install .\plugins\mcmops
agy plugin list
```

确认列表中显示 `mcmops` 已启用，再在含 `LOCK.md` 的赛题目录新开会话。请助手报告会话开始时收到的 `[McmOps SessionBrief]` 进度摘要，并与本题状态对照。没有摘要时，先按 [Agent 工作区](#agent-工作区)手动读取进度。

冻结保护只覆盖插件能识别的编辑操作。终端命令和外部编辑器仍可直接改文件，改稿后要重新检查相关结果。

### CLI 命令行

想自己操作或核实助手的结果时，在仓库根目录打开 PowerShell。下面两条命令只查看帮助和可复用的脚本列表，无需安装插件。

```powershell
python .\scripts\mcmops.py --help
python .\scripts\mcmops.py list-snippets
```

看到命令和脚本列表后，按需选择[新建工程](#新建工程)或[接手已有工程](#接手已有工程)。需要查库、提取脚本、冻结计算或登记正文核对时，查[命令行手册](docs/CLI_MANUAL.md)。

### Obsidian 知识库

1. 在 Obsidian 中选择“打开文件夹作为仓库”，指向 McmOps 下的 [`vault/`](vault/) 文件夹。只查资料无需 Python 或 AI。
2. 打开 [`00_MOC_总览.md`](vault/00_MOC_总览.md)，点击其中的双向链接进入对应条目。也可以直接用 Markdown 阅读器打开下方的分类索引。
3. 先查[概念与指标](vault/01_概念翻译字典.md)，再看[算法适用条件与失效边界](vault/02_算法路由与失效边界表.md)。选定方法后，把适用理由、风险和验证办法记入本题总纲。

需要复用绘图或求解代码时，从[组件索引](vault/03_视觉与代码组件库/_INDEX.md)找到脚本，将副本放进赛题工程再修改。保留知识库原件，方便其他队员继续使用。

## 跟着流程做题

**先列清单，再逐问推进。** 每一问都要写清楚用什么数据、最后交什么、怎么判断做对了。算完一问就写对应章节，趁队友还记得推导过程，把图表和正文里的数字对一遍。

从左上角开始读。图中的 [`WORKFLOW.md`](templates/contest-mva/WORKFLOW.md) 是协作指南，[`OUTLINE.md`](templates/contest-mva/OUTLINE.md) 是团队持续更新的解题总纲。

[![McmOps 详细工作流。读题并确定主备路线后，逐问求解、验证、冻结、写作和核对，再更新总纲。还有未完成的问题就继续下一问，全部完成后整合全文、审稿并检查摘要和交付文件。](docs/images/mcmops-workflow.png)](docs/images/mcmops-workflow.png)

读到右侧的“全部问题完成”时，检查每一问的计算结果和论文正文是否都已核对。还有缺项就回到对应步骤。全部通过后，再请队友站在评审的角度找出证据不足或前后矛盾的地方，这就是图中的“对抗审稿”。

如果只用聊天窗口，可以把允许分享的材料和团队思路放进同一段对话，再发下面这段话。

> 先列出你实际读到的材料和缺失项。按原题逐问整理目标、输入、交付物和验收条件，标出哪些问题依赖其他结果。最后只给出第一步，先别计算。

把核对过的总纲保存到团队共享文档。普通聊天窗口不会自动更新本地文件。[继续学习如何做完一问 →](docs/TUTORIAL.md)

## 在本地管理赛题

命令行工具负责创建目录、记录进度和检查文件。团队负责选择方法、运行求解程序、判断结论是否可信。以下操作使用 **Python 3 和 PowerShell**，无需安装插件或第三方 Python 包。具体求解和绘图脚本可能另有依赖。

在 **McmOps 仓库根目录**打开 PowerShell，先运行下面两行。看到命令列表后，在同一窗口选择新建或接手。

```powershell
$Cli = (Resolve-Path .\scripts\mcmops.py).Path
python $Cli --help
```

### 新建工程

准备一个位于 McmOps 仓库外、可以长期保存的新目录。按提示输入完整路径。美赛 MCM/ICM 选择 `mcm`，国赛选择 `cumcm`。

```powershell
$Name = Read-Host '项目名称'
$Mode = Read-Host '赛制（mcm 或 cumcm）'
$Tasks = Read-Host '小问数量（1 到 8）'
$Contest = Read-Host '新赛题目录的完整路径'
python $Cli init --name $Name --mode $Mode --tasks $Tasks --out $Contest
if ($LASTEXITCODE -ne 0) { throw '初始化失败，请查看上方报错' }
python $Cli status --dir $Contest
```

出现 `INIT_CONTEST_OK` 后，核对各问是否都显示 `PENDING`（待开始）。把题目和原始附件放进新目录的 `data/raw/`，按[拆题步骤](docs/TUTORIAL.md#拆题并安排顺序)填写新目录中的 `OUTLINE.md`。请保留原有标题和写作进度字段，方便工具识别每一问。

### 接手已有工程

直接读取原目录，保留已有进度。下面两条 Python 命令分别打印当前状态和总纲。

```powershell
$Contest = Read-Host '已有赛题目录的完整路径'
python $Cli status --dir $Contest
python $Cli outline --dir $Contest
```

先看总纲顶部的“下一步”，再检查相应文件是否齐全。看到 `FROZEN`（计算已冻结）时，还要看正文是否已核对。遇到缺文件或待复核提示，查[命令行手册](docs/CLI_MANUAL.md)。

## 资料放在哪里

| 位置 | 内容 |
| --- | --- |
| [`vault/`](vault/) | 赛前可用 Obsidian 打开的知识库。查[概念与指标](vault/01_概念翻译字典.md)、[算法适用条件](vault/02_算法路由与失效边界表.md)、[图表与代码](vault/03_视觉与代码组件库/)、[非常规思路](vault/04_野路子破局点档案/)和[验证方法](vault/05_验证与写作弹药库.md) |
| [`templates/contest-mva/`](templates/contest-mva/) | 新赛题工程的模板，含[协作流程](templates/contest-mva/WORKFLOW.md)、[写作规范](templates/contest-mva/paper/WRITING.md)和[交卷清单](templates/contest-mva/RUNBOOK.md) |
| [`scripts/`](scripts/) · [`plugins/`](plugins/) | 本地命令行工具和可选插件，配置方式见[项目说明](docs/PROJECT.md) |
| [`distill/`](distill/) | 赛前整理论文的材料与[进度台账](distill/MANIFEST.md)，日常做题无需重新整理 |

实际比赛中，请把数据、代码和论文保存在**独立的赛题目录**里。修改仓库里的模板不会同步更新已创建的工程。

## 许可与署名

McmOps 按内容类型分别授权。复制一段代码、改编一篇教程和转载一张论文截图，适用的条件各不相同。

| 使用的内容 | 适用许可 | 分享或再分发时怎么做 |
| --- | --- | --- |
| 原创程序、插件、Skill、竞赛工程模板、代码片段 | [MIT](LICENSE) | 可以修改和商用。分发软件副本或实质性部分时，保留版权声明和许可声明 |
| 原创教程、工作流图、知识卡片和分析文字 | [CC BY 4.0](LICENSE-DOCS) | 可以转载、改编和商用。注明作者、来源和许可链接，标明所做修改并保留适用的已有声明 |
| 论文页图、赛题附件、引文及其他外部素材 | [第三方素材声明](THIRD_PARTY_NOTICES.md) | 按原始来源的条件核实使用权限。项目的两份许可均不覆盖这些内容 |

**代码范围**包括 `scripts/`、`tests/`、`plugins/`、`.agents/skills/`、`templates/`、`vault/99_模板/` 和知识库中的 `snippets/`。这些目录中的原创操作说明、根目录的 `AGENTS.md` 和文档内可独立复用的原创代码示例也适用 MIT。

**文档范围**包括本页、`docs/`、`distill/` 的原创说明，以及 `vault/` 中除上述代码和模板以外的原创内容。文档中的引用和嵌入素材仍按各自来源处理。具体例外见[素材清单](THIRD_PARTY_NOTICES.md)。

转载原创文档时，可使用下面的署名，替换文档标题、原文地址和改动说明。原样转载可写“未修改”。

> 《文档标题》出自 [墨规 McmOps](https://github.com/minJohnzi/McmOps)，© 2026 minJohnzi 与 McmOps 贡献者，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans) 授权。原文见 [原文地址]。本次转载未修改原文。

两份许可只适用于你复用的项目内容。使用工具完成自己的论文，并不会自动改变你对原创成果的授权选择。参赛时仍须遵守当届比赛的引用、工具使用和披露要求。
