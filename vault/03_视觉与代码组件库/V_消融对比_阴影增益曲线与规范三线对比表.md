---
type: visual
chart_category: 综合评价
visual_reviewed: true
palette: ["#1F77B4", "#2E8B57", "#A6CEE3", "#2D3748"]
sources:
  - "[[90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card|22C-P3]]"
updated: 2026-11-25
tags: [asset/visual, stage/可视化]
---

# 视觉资产：阴影增益消融对比与规范三线结果表

## 1. 高分原图样例（人工视觉复核确认）

![[assets/2022_MCM_C_paper_03_2224507_p19.png]]

## 2. 适用表达的信息关系
- 用于 `Base Model -> Revised/Augmented Model` 的**消融对比展示**：上方双曲线+阴影面积填充给出直观视觉增益，下方紧接标准三线表给出精确量化指标，完美契合 COMAP `Model Revision` 高分要求。
- ⚠️ **口径修正提醒**：原图 Tab.4 将年化收益率直接除以 365 当作日均收益率（算术误除），复刻时日均复合收益务必改为 $(1+R_{\text{ann}})^{1/365}-1$，并补充 `Max Drawdown` 与 `Sharpe Ratio` 列及最优值加粗。

## 3. 配色方案与版面布局拆解
- **主色板（HEX）**：改进策略深蓝 `#1F77B4`、基线绿色 `#2E8B57`、中间增益阴影浅蓝 `#A6CEE3`（`alpha=0.35`）。
- **版面结构**：曲线间阴影直接标注 `Additional benefits from optimization models`，上行图、下行三线表紧凑联动，一眼扫完定性视觉+定量差距。

## 4. 可直接复用的代码片段与溯源
- 绘图脚本：`snippets/plotting/equity_curve_with_inset_zooms.py`（内置阴影消融对比画法）
- 溯源双链：[[90_蒸馏档案/collisions/2022_MCM_C_collision|22C对撞]] · [[90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card|22C-P3]]
