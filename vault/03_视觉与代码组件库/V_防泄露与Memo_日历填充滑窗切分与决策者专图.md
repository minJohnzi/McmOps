---
type: visual
chart_category: 流程图
visual_reviewed: true
palette: ["#2B6CB0", "#E67E22", "#27AE60", "#EDF2F7", "#E8F8F5"]
sources:
  - "[[90_蒸馏档案/cards/2022_MCM_C/paper_02_2208834_card|22C-P2]]"
  - "[[90_蒸馏档案/cards/2022_MCM_C/paper_01_2200688_card|22C-P1]]"
updated: 2026-11-25
tags: [asset/visual, stage/可视化]
---

# 视觉资产：防泄露日历填充、滑窗切分与 Memo 决策者专图

## 1. 高分原图样例（人工视觉复核确认）

![[assets/2022_MCM_C_paper_02_2208834_p07.png]]

![[assets/2022_MCM_C_paper_02_2208834_p13.png]]

![[assets/2022_MCM_C_paper_01_2200688_p15.png]]

![[assets/2022_MCM_C_paper_02_2208834_p22.png]]

![[assets/2022_MCM_C_paper_02_2208834_p23.png]]

## 2. 适用表达的信息关系
- **极简数据清洗图（`22C-P2` p.7 Fig.4）**：用方格序列与箭头用 1/6 页版面讲清楚“休市日 `NaN` 严格单向前向填充”。
- **防未来泄露时间轴切分 + 网络维度图（`22C-P2` p.13 Fig.9）**：用双色时间轴把训练集（200d）与样本外回测集（1600d）物理隔离，右侧虚线框标注 `(m, 30, 20)` 张量维。
- **扩展窗 vs 固定滑窗对比（`22C-P1` p.15 Fig.8）**：横向编号方格 + 上下括号直观对比历史覆盖窗口推进方式。
- **Memo 专用图（`22C-P2` p.22–23）**：用极简 `Strategy <-> Backtesting system` 闭环向非技术客户保证 `price data up to that day` 无作弊，再以绿底半透明面积图直观收尾。

## 3. 配色方案与版面布局拆解
- **主色板（HEX）**：时间轴蓝 `#2B6CB0`、滑窗橙 `#E67E22`、Memo 赢家绿 `#27AE60`（浅底 `#E8F8F5`）。
- **高分细节**：面向非技术受众的 Memo 切忌直接贴密密麻麻的代码/双栏表，使用“隔离机制小图 + 一张面积净值对比图”最具说服力。

## 4. 溯源双链
- [[90_蒸馏档案/collisions/2022_MCM_C_collision|22C对撞]] · [[90_蒸馏档案/cards/2022_MCM_C/paper_02_2208834_card|22C-P2]]
