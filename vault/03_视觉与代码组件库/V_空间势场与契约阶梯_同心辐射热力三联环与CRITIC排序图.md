---
type: visual
chart_category: 空间势场与结构评价
visual_reviewed: true
palette: ["#0F172A", "#2563EB", "#14B8A6", "#FACC15", "#F1F5F9"]
sources:
  - "[[90_蒸馏档案/cards/2026_ICM_D/paper_01_2610917_card|26D-P1]]"
updated: 2026-11-25
tags: [asset/visual, stage/可视化]
---

# 视觉资产：空间势场同心辐射热力图、三联环形与 CRITIC 排序组合图

## 1. 高分原图样例（人工视觉复核确认）

![[assets/2026_ICM_D_paper_01_2610917_p06.png]]

![[assets/2026_ICM_D_paper_01_2610917_p12.png]]

![[assets/2026_ICM_D_paper_01_2610917_p17.png]]

![[assets/2026_ICM_D_paper_01_2610917_p19.png]]

## 2. 适用表达的信息关系
- **p.6 Fig.4（三联环形比例图）**：无水印；三环并列+蓝灰单色渐变，总盘数字嵌于圆心、百分比拉线外标，适合多期收入/结构演化对比。
- **p.12 Fig.7（CRITIC 权重表 + 降序条形复合图）**：左侧用胶囊色标与 `CORE METRIC` 框突出不同岗位关键指标权重，右侧按个体排序并末端标数（仅右下最末 4 柱轻触水印）。
- **p.17 Fig.9（空间势场连续热力 + 同心辐射圈）**：无水印；以深蓝到亮黄连续势场热力底图叠加目标中心 25%/50% 同心圈并标出竞争者相对位置，高分选址与竞争评估通用板式。
- **p.19 Fig.11（四阶梯契约跃迁阶梯）**：无水印；灰绿阶梯+趋势箭头直观传达时间跨度与治理权递增关系。
- **⚠️ 复用警示**：`26D-P1` 正文 Fig.7 为 2025 阵容而 Table 4 为 2024 阵容且部分美元数脱节，**仅借鉴图表视觉构图与排版，严禁直接引用原图数值**。

## 3. 配色方案与版面布局拆解
- **主色板（HEX）**：势场深蓝 `#0F172A`、标准商务蓝 `#2563EB`、青绿 `#14B8A6`、核心高亮金黄 `#FACC15`、浅灰阶梯底 `#F1F5F9`。

## 4. 可直接复用的代码片段与溯源
- 配套绘图脚本：`snippets/plotting/potential_field_and_cliff_tradeoff.py`
- 配套求解脚本：`snippets/solvers/spatial_bipartite_matching_and_cliff_gate.py`
- 溯源双链：[[90_蒸馏档案/collisions/2026_ICM_D_collision|26D对撞]] · [[90_蒸馏档案/cards/2026_ICM_D/paper_01_2610917_card|26D-P1]]
