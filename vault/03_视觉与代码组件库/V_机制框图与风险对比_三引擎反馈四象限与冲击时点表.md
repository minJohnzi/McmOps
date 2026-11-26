---
type: visual
chart_category: 架构框图与风险决策表
visual_reviewed: true
palette: ["#15803D", "#2563EB", "#D97706", "#DC2626", "#F8FAFC"]
sources:
  - "[[90_蒸馏档案/cards/2026_ICM_D/paper_02_2615887_card|26D-P2]]"
updated: 2026-11-25
tags: [asset/visual, stage/可视化]
---

# 视觉资产：三引擎反馈架构、四象限解耦、双刻度条形图与冲击时点对照表

## 1. 高分原图样例（人工视觉复核确认）

![[assets/2026_ICM_D_paper_02_2615887_p06.png]]

![[assets/2026_ICM_D_paper_02_2615887_p10.png]]

![[assets/2026_ICM_D_paper_02_2615887_p11.png]]

![[assets/2026_ICM_D_paper_02_2615887_p14.png]]

![[assets/2026_ICM_D_paper_02_2615887_p15.png]]

![[assets/2026_ICM_D_paper_02_2615887_p21.png]]

![[assets/2026_ICM_D_paper_02_2615887_p22.png]]

## 2. 适用表达的信息关系
- **p.6 Fig.2 & p.11 Fig.5（总览框图与三列闭环架构）**：无水印（Fig.5 正文误印引用为 Fig.8）；扁平图标与底部 `Environmental Constraints` / `Decision Feedback` 回流线极其规范。
- **p.10 Fig.4（四象限底色解耦散点图）**：无水印；通过柔和四色底区与均值虚线将双维绩效/商业外溢直观划层。
- **p.14 Tab.2 & p.22 Tab.4（分群评价表与突发冲击三时点表）**：均无水印；Tab.2 用合并分组首列与红绿斜体效率标签提升扫读效率，Tab.4 用时点对照展示“越接近截止日越趋收缩”的鲁棒切换。
- **p.15 Fig.6（双刻度水平条形对照）& p.21 Fig.9（敏感性双图模板）**：主图区无水印，适合“高效率 vs 低效率”异尺度并排比较与权重扫描对照。
- **⚠️ 严格数据排雷警告**：
  1. `p.14 Tab.2` 每行反推出的 $\lambda_{\text{CSE}}$ 各不相同，仅参考三线分层排版；
  2. `p.15 Fig.6` 误把 `"Team Totals"` 作为单名成员入柱且遗漏 Wiggins；
  3. `p.21 Fig.9a` 纵轴仅 10–90 且 Retrenchment 全程低于 Baseline，与正文及摘要声称的 `Z=189.6` 严重自相矛盾——**严禁复用原图数据**！

## 3. 配色方案与版面布局拆解
- **主色板（HEX）**：高绩效森林绿 `#15803D`、架构蓝 `#2563EB`、警告橙 `#D97706`、风险红 `#DC2626`、底色灰 `#F8FAFC`。

## 4. 可直接复用的代码片段与溯源
- 配套绘图脚本：`snippets/plotting/potential_field_and_cliff_tradeoff.py`
- 溯源双链：[[90_蒸馏档案/collisions/2026_ICM_D_collision|26D对撞]] · [[90_蒸馏档案/cards/2026_ICM_D/paper_02_2615887_card|26D-P2]]
