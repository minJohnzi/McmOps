---
name: mcm-distill-pipeline
description: >-
  Executes the offline Map-Reduce knowledge distillation pipeline for
  mathematical modeling top-award papers (CUMCM, MCM/ICM, GMCM). Use when
  inspecting raw competition PDFs in distill/raw/, generating single-paper
  Map anatomy cards, synthesizing multi-paper Reduce collision reports,
  extracting high-score figures, or pruning and promoting verified atomic
  knowledge entries into the Obsidian vault/.
---

# McmOps 离线知识蒸馏流水线（Map-Reduce）

本 Skill 将历年顶奖论文（原题 + 同题 2–4 篇不同流派顶奖 PDF）去背景化提纯为 **Obsidian 兼容的原子级静态知识资产**（`vault/`），并打通 `90_蒸馏档案/` 的双向链接溯源。

## 核心防过拟合五铁律（全程强制）

1. **剥离具体行业背景（Domain Stripping）**：提纯进 `vault/` 正式区（`01`–`05`）的条目必须剥离原题行业外壳，抽象为通用数学结构与 `IF-THEN` 触发条件。**严禁沉淀“整篇解题流水线模板”**。
2. **强制失效边界（`FAILURE_MODE`）**：任何算法路由规则必须附带明确适用前提与禁用红线（样本量、维度、线性/凸性、缺失率、求解耗时等）。无 `FAILURE_MODE` 不得入库。
3. **保护异常值（Outlier Preservation）**：Reduce 对撞时**严禁平均化抹杀**，必须单独摘出仅 1 篇使用的跨学科或反常规破局点；同时主动剔除“仅靠排版加分但模型存疑”的顶奖噪声。
4. **页码热力定位 + 多模态视觉直读（严禁纯文本盲评）**：`page-map` 与 `extract-text` 仅用于零漏页定位。凡涉及**核心公式推导页、主结果/消融表页、矢量/光栅图表页及公式嵌图页**，必须通过 `render-pages` 渲染 PNG（或原生 PDF 视觉读取）再用 `read_file` **亲眼看图核验**后，才允许写入解剖卡。
5. **宁缺毋滥与先复核后入库**：模板中所有维度遵循**“本篇有真实高价值信号则精炼提取，无则留空或写‘无’，严禁为了填满表格硬凑水话”**；未经人类勾选确认与视觉复核的候选条目只停留在对撞报告，严禁直接写入 `01`–`05`。

---

## 推荐人工切换模型配比（运行提示）

- **Stage 1（Map 单篇解剖）**：优先切换 **Gemini 4 Neon（`xhigh`）**，高吞吐精准拆解数据治理、公式转化、指标、视觉亮点与页码。
- **Stage 2（Reduce 同题对撞）**：优先切换 **Gemini 4 Carbon（`Max`）**，深度对比多流派分叉代价、过滤顶奖噪声、提纯高价值 `IF-THEN` 规则与挖掘隐蔽 Outlier。

---

## 四阶段标准作业流程（SOP）

### Stage 0：入库盘点与零漏页探测（Intake）

1. 扫描 `distill/raw/` 下待处理赛题目录（命名规范：`<年份>_<赛制>_<题号>`，如 `2024_CUMCM_A`、`2024_MCM_C`）：
   ```bash
   python .agents/skills/mcm-distill-pipeline/scripts/pdf_inspect.py scan distill/raw
   ```
2. 核对单题齐备度：1 份原题（`problem.pdf` / `problem.md`）+ 2–4 篇顶奖论文（推荐 3 篇不同流派：`paper_01.pdf` ~ `paper_03.pdf`）。
3. 对每篇 PDF 运行 `page-map`（逐页探测字符数、光栅图数与矢量绘图对象数，防止漏掉公式嵌图与矢量图表页）并导出页码定位文本至 `distill/.tmp/<problem_id>/`：
   ```bash
   python .agents/skills/mcm-distill-pipeline/scripts/pdf_inspect.py page-map distill/raw/<problem_id>/paper_01.pdf
   python .agents/skills/mcm-distill-pipeline/scripts/pdf_inspect.py extract-text distill/raw/<problem_id>/paper_01.pdf --out distill/.tmp/<problem_id>/paper_01.txt
   ```
4. 同步登记至 `distill/MANIFEST.md`。

### Stage 1：Map · 单篇结构化解剖（热力定位 + 多模态视觉直读）

每次专注解剖 **1 道原题 + 1 篇顶奖论文**：

1. **综合定位关键页**：结合 `page-map` 自动标出的 `RASTER_IMG` / `VECTOR_FIG/TBL` / `SCANNED?` 页码与 `extract-text` 目录，确定需要视觉直读的全部关键页（摘要/流程图、数据清洗与参数标定页、核心数学转化/推导页、主结果与对比表页、敏感性图表页）。
2. **强制视觉直读**：渲染上述关键页至临时目录，并用 `read_file` 逐页视觉核验公式上下标、约束形式、表格密度与图表配色布局：
   ```bash
   python .agents/skills/mcm-distill-pipeline/scripts/pdf_inspect.py render-pages distill/raw/<problem_id>/paper_01.pdf --pages 1,3,6-9,14 --dpi 160 --out distill/.tmp/<problem_id>/pages_paper_01
   ```
3. **输出解剖卡**：按 [map_card_template.md](./references/map_card_template.md) 输出至：
   `vault/90_蒸馏档案/cards/<problem_id>/<paper_id>_card.md`
4. **Map 自检清单**：
   - [ ] Frontmatter 已如实填写 `visual_verified_pages`（实际看图核验过的页码）。
   - [ ] 已检查前置数据治理/参数标定、核心数学转化技巧（线性化/多目标/离散化等）与 `FAILURE_MODE`。
   - [ ] 图表/对比表评价完全基于看图实评，无臆测；无亮点项已留空而非硬凑。
5. 更新 `distill/MANIFEST.md` 进度。

### Stage 2：Reduce · 同题多流派对撞

当同一道题下 ≥ 2 篇（推荐 3 篇）Map 解剖卡全部完成时触发：

1. 同时读取原题概要及 `vault/90_蒸馏档案/cards/<problem_id>/` 下全部解剖卡。
2. 按 [reduce_collision_template.md](./references/reduce_collision_template.md) 输出对撞报告至：
   `vault/90_蒸馏档案/collisions/<problem_id>_collision.md`
3. 重点校验：
   - 必须结合各篇 Map 第 8 节（魔鬼挑刺）主动**过滤顶奖噪声**，拒绝将有瑕疵的做法包装成通用规则。
   - 覆盖全部五大正式资产槽位（`01` 概念、`02` 数据治理/算法路由/数学转化、`03` 图表对比表/代码、`04` 野路子、`05` 验证/耦合/机理解读/摘要与 Memo/防御话术）。
   - 报告末尾给出待人工剪枝勾选的 Checkbox 清单，并更新 `distill/MANIFEST.md`。

### Stage 3：人工视觉复核与剪枝入库（Prune & Promote）

仅在人类审阅对撞报告并明确勾选/指定晋升条目后执行：

1. **高清图表/表格归档**：对人类确认收录的高分图表或对比表页，渲染高清 PNG（220 DPI）至 `vault/03_视觉与代码组件库/assets/`：
   ```bash
   python .agents/skills/mcm-distill-pipeline/scripts/pdf_inspect.py render-pages distill/raw/<problem_id>/paper_01.pdf --pages 8,14 --dpi 220 --prefix <problem_id>_paper01 --out vault/03_视觉与代码组件库/assets
   ```
2. **代码组件干净重建并验证**：凡人类勾选晋升 `snippets/plotting/` 或 `snippets/solvers/` 的代码模板，**严禁直接照抄 PDF 残缺附录**，必须按论文逻辑用最小合成数据干净重写并在本地运行通过验证后再入库。
3. **按轻量化 Schema 合入 `vault/`**（严格遵循 [vault_entry_schemas.md](./references/vault_entry_schemas.md)，每条带 `[[90_蒸馏档案/...]]` 双链溯源）：
   - **单表增量追加**：`01_概念翻译字典.md`、`02_算法路由与失效边界表.md`、`05_验证与写作弹药库.md`。
   - **独立卡片与代码组件**：`03_视觉与代码组件库/` 与 `04_野路子破局点档案/`，并同步更新各自 `_INDEX.md`。
4. 更新对撞报告 `status: promoted` 及 `distill/MANIFEST.md` 资产计数。

---

## 配套参考与脚本

- 单篇 Map 解剖卡模板：[references/map_card_template.md](./references/map_card_template.md)
- 同题 Reduce 对撞模板：[references/reduce_collision_template.md](./references/reduce_collision_template.md)
- Obsidian Vault 入库 Schema 与双链规范：[references/vault_entry_schemas.md](./references/vault_entry_schemas.md)
- PDF 盘点、逐页热力探测与渲染脚本：[scripts/pdf_inspect.py](./scripts/pdf_inspect.py)
