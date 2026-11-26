---
type: visual
chart_category: 时序对比
visual_reviewed: true
palette: ["#1F4E78", "#2E8B57", "#D95F02", "#E6F0FA", "#E8F5E9", "#F3E5F5"]
sources:
  - "[[90_蒸馏档案/cards/2024_MCM_A/paper_02_2424371_card|24A-P2]]"
  - "[[90_蒸馏档案/cards/2024_MCM_A/paper_03_2425397_card|24A-P3]]"
  - "[[90_蒸馏档案/cards/2024_MCM_A/paper_01_2405424_card|24A-P1]]"
updated: 2026-11-25
tags: [asset/visual, stage/可视化]
---

# 视觉资产：阶段分区底色与双局部放大恢复图

## 1. 高分原图样例（人工视觉复核确认）

![[assets/2024_MCM_A_paper_03_2425397_p18.png]]

![[assets/2024_MCM_A_paper_02_2424371_p15.png]]

![[assets/2024_MCM_A_paper_01_2405424_p16.png]]

## 2. 适用表达的信息关系
- 展示长周期仿真中施加突发冲击（政策干预、灾害脉冲、断供）后的多组分偏离幅值、超调反弹与恢复时长 $t_\Delta$。
- 解决“长周期里局部冲击细节被压缩成一条竖线、或者小量级组分被大组分遮挡”的痛点。

## 3. 配色方案与版面布局拆解
- **主色板（HEX）**：深海蓝 `#1F4E78`（主体）、松石绿 `#2E8B57`（对比组）、危机橙 `#D95F02`（冲击箭头/竖线）、三段浅底色 `#E6F0FA` / `#E8F5E9` / `#F3E5F5`。
- **版面结构与标注技法**：
  1. **主图 + 左右双局部放大子图（`24A-P3` p.18）**：虚线框选冲击窗口，左右分别放大“主目标物种”与“小量级底层群落”，用红点锚定 $t_1, t_2$ 并以双向箭头直标 `Recovery Time`。
  2. **三阶段背景铺底 + 顶部括号标尺（`24A-P2` p.15）**：划分 `Adjustment / Stabilization / Recovery` 三段浅底色，参数变化用双向红箭头直接内嵌标注。
  3. **双轴虚实分层（`24A-P1` p.16）**：左轴黑/蓝实线突出焦点主体，浅蓝虚线弱化背景群落，右轴橙红呈现总量。

## 4. 可直接复用的代码片段与溯源
- 绘图脚本：`snippets/plotting/inset_zoom_recovery_timeseries.py`
- 溯源双链：[[90_蒸馏档案/collisions/2024_MCM_A_collision|24A对撞]] · [[90_蒸馏档案/cards/2024_MCM_A/paper_03_2425397_card|24A-P3]]
