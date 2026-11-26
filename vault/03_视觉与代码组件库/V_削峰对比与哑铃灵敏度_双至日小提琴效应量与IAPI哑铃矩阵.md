---
type: visual
chart_category: 分布效应与组合敏感图
visual_reviewed: true
palette: ["#1E293B", "#DC2626", "#2563EB", "#F97316", "#F8FAFC"]
sources:
  - "[[90_蒸馏档案/cards/2026_ICM_E/paper_03_2629656_card|26E-P3]]"
updated: 2026-11-25
tags: [asset/visual, stage/可视化]
---

# 视觉资产：并排时空削峰热力图、小提琴效应量与 `IAPI` 哑铃组合敏感矩阵

## 1. 高分原图样例（人工视觉复核确认）

![[assets/2026_ICM_E_paper_03_2629656_p15.png]]

![[assets/2026_ICM_E_paper_03_2629656_p16.png]]

![[assets/2026_ICM_E_paper_03_2629656_p20.png]]

![[assets/2026_ICM_E_paper_03_2629656_p21.png]]

## 2. 适用表达的信息关系
- **p.15 Fig.9（改造前后共用色标时空热力对比）**：完全无水印；并排呈现 `Day × Hour` 能量脉冲削峰区（10:00–16:00）而不损早晚有益负荷。
- **p.16 Fig.11（双至日逐时机制校验折线图）**：完全无水印；用水平虚线箭头标示峰值削减（`-22.7 kW`）与浅橙阴影保留被动收益区。
- **p.20 Fig.16（小提琴 + 内嵌箱线 + 原始散点 + `Cohen's d`）**：完全无水印；同时报告分布形态、中位数降幅（`2.59°C -> 0.88°C`）与统计学效应量 `Cohen's d = 2.11`，实证极稳。
- **p.21 Fig.18 & Fig.19（相对基准 3D 柱阵 + 哑铃与排序柱状组合敏感矩阵）**：主图区几乎全净；Fig.19 左右共轴拼接“总体 `IAPI`（红点）vs 分项效率（蓝空圈）”正负分化哑铃图和 $|\rho|$ 降序柱图，是顶刊级敏感性归因组合图模版。

## 3. 配色方案与版面布局拆解
- **主色板（HEX）**：深碳 `#1E293B`、主效应绯红 `#DC2626`、子指标对照蓝 `#2563EB`、峰值暖橙 `#F97316`、背景亮灰 `#F8FAFC`。

## 4. 可直接复用的代码片段与溯源
- 配套绘图脚本：`snippets/plotting/spatiotemporal_heatmap_and_dumbbell_sensitivity.py`
- 配套求解脚本：`snippets/solvers/implicit_2r2c_thermal_and_nsga_shading.py`
- 溯源双链：[[90_蒸馏档案/collisions/2026_ICM_E_collision|26E对撞]] · [[90_蒸馏档案/cards/2026_ICM_E/paper_03_2629656_card|26E-P3]]
