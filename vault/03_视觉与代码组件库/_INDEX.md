---
type: index
module: 03_视觉与代码组件库
tags: [index, asset/visual, asset/code]
---

# 03 · 视觉与代码组件库索引

> 同时承载经**人工视觉复核**的高分视觉资产（图表、流程图、**高密度对比/消融表**原图截图与版式拆解）以及**用最小合成数据干净重写并本地跑通验证**的可复用代码模板（`snippets/plotting/` 绘图脚本 + `snippets/solvers/` 求解器与灵敏度脚本）。
> 视觉卡片命名：`V_<类别>_<简短特征>.md` | 模板：`[[99_模板/tpl_视觉与代码资产]]`

---

## 1. 高分视觉资产卡片（图表 / 流程图 / 高密度对比表）

| 视觉卡片 | 类型（图/流程图/对比表） | 核心表达的信息关系 | 主色板（HEX）或版式要点 | 配套代码脚本 | 溯源双链与页码 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [[03_视觉与代码组件库/V_流程图_双栏模块化总架构与机理通量图\|V_流程图_双栏模块化总架构与机理通量图]] | 流程图 / 机理图 | 模块耦合总架构与“图即方程组”通量 | `#8E7CC3` `#93C47D` `#76A5AF` 虚线分栏 | — | [[90_蒸馏档案/cards/2024_MCM_A/paper_02_2424371_card\|24A-P2]] p.4, p.11; [[90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card\|22C-P3]] p.4 |
| [[03_视觉与代码组件库/V_时序扰动_阶段分区底色与双局部放大恢复图\|V_时序扰动_阶段分区底色与双局部放大恢复图]] | 时序扰动主图 | 多群落脉冲冲击偏离、超调与恢复时长 | `#1F4E78` `#2E8B57` `#D95F02` 三段浅底色 | `snippets/plotting/inset_zoom_recovery_timeseries.py` | [[90_蒸馏档案/cards/2024_MCM_A/paper_03_2425397_card\|24A-P3]] p.18; [[90_蒸馏档案/cards/2024_MCM_A/paper_02_2424371_card\|24A-P2]] p.15; [[90_蒸馏档案/cards/2024_MCM_A/paper_01_2405424_card\|24A-P1]] p.16 |
| [[03_视觉与代码组件库/V_指标释义_3R几何定义与实虚线有效域切分\|V_指标释义_3R几何定义与实虚线有效域切分]] | 释义示意图 | 3-R 指标曲线几何间距与实/虚线有效域 | `#1A1A1A` `#2B6CB0` `#DD6B20` `#EBF8FF` | — | [[90_蒸馏档案/cards/2024_MCM_A/paper_02_2424371_card\|24A-P2]] p.18; [[90_蒸馏档案/cards/2024_MCM_A/paper_01_2405424_card\|24A-P1]] p.13 |
| [[03_视觉与代码组件库/V_敏感性分析_内嵌放大窗多参曲线与高原平台图\|V_敏感性分析_内嵌放大窗多参曲线与高原平台图]] | 敏感性分析图 | 多参分离曲线簇、高原平台与单柱高亮 | `#E76F51` `#264653` `#5C6BC0` `#FFF3E0` | — | [[90_蒸馏档案/cards/2024_MCM_A/paper_03_2425397_card\|24A-P3]] p.23; [[90_蒸馏档案/cards/2022_MCM_C/paper_02_2208834_card\|22C-P2]] p.16 |
| [[03_视觉与代码组件库/V_策略主图_三局部放大窗交易打点净值图\|V_策略主图_三局部放大窗交易打点净值图]] | 时序决策主图 | 长期净值演进 + 三局部放大窗买卖徽章 | `#2E8B57` `#1F77B4` `#D62728` 引线子图 | `snippets/plotting/equity_curve_with_inset_zooms.py` | [[90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card\|22C-P3]] p.16, p.18 |
| [[03_视觉与代码组件库/V_消融对比_阴影增益曲线与规范三线对比表\|V_消融对比_阴影增益曲线与规范三线对比表]] | 消融图 + 三线表 | Base vs Revised 阴影差值增益与量化对比 | `#1F77B4` `#2E8B57` `#A6CEE3` | `snippets/plotting/equity_curve_with_inset_zooms.py` | [[90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card\|22C-P3]] p.19 |
| [[03_视觉与代码组件库/V_费率敏感性_渐变曲线簇与解析闭式拟合叠加图\|V_费率敏感性_渐变曲线簇与解析闭式拟合叠加图]] | 敏感性拟合图 | 多档费率衰减簇与闭式解析拟合重合验证 | `#8B0000` `#D73027` `#FC8D59` `#2B6CB0` | `snippets/solvers/leak_free_backtest_and_fee_decay.py` | [[90_蒸馏档案/cards/2022_MCM_C/paper_02_2208834_card\|22C-P2]] p.19 |
| [[03_视觉与代码组件库/V_防泄露与Memo_日历填充滑窗切分与决策者专图\|V_防泄露与Memo_日历填充滑窗切分与决策者专图]] | 示意图 / Memo 图 | 前向填充、200/1600 切分、滑窗与 Memo 隔离流 | `#2B6CB0` `#E67E22` `#27AE60` `#E8F8F5` | — | [[90_蒸馏档案/cards/2022_MCM_C/paper_02_2208834_card\|22C-P2]] p.7,13,22,23; [[90_蒸馏档案/cards/2022_MCM_C/paper_01_2200688_card\|22C-P1]] p.15 |
| [[03_视觉与代码组件库/V_拓扑与政策闭环_串联水库剖面GIS运输与经济闭环图\|V_拓扑与政策闭环_串联水库剖面GIS运输与经济闭环图]] | 拓扑与机制图 | 大坝剖面、串联守恒网络、GIS 辐射运输与经济政策闭环（含 p.8 避坑） | `#3B82F6` `#60A5FA` `#F59E0B` `#10B981` | `coupled_reservoir_dispatch_lp_and_tradeoff.py` | [[90_蒸馏档案/cards/2022_MCM_B/paper_01_2200084_card\|22B-P1]] p.14; [[90_蒸馏档案/cards/2022_MCM_B/paper_03_2228168_card\|22B-P3]] p.8,10,12 |
| [[03_视觉与代码组件库/V_结构与敏感性_双层嵌套环形图与离散阶梯拐点线\|V_结构与敏感性_双层嵌套环形图与离散阶梯拐点线]] | 结构占比与敏感性 | 区域-部门嵌套环形占比图 + 离散续航阶梯敏感性曲线 | `#1D4ED8` `#0EA5E9` `#D97706` `#DC2626` | `nested_donut_and_step_sensitivity.py` | [[90_蒸馏档案/cards/2022_MCM_B/paper_01_2200084_card\|22B-P1]] p.11,18; [[90_蒸馏档案/cards/2022_MCM_B/paper_03_2228168_card\|22B-P3]] p.14 |
| [[03_视觉与代码组件库/V_对照表与杂志排版_双对象对称表值率双表与Article版式\|V_对照表与杂志排版_双对象对称表值率双表与Article版式]] | 表格与专栏排版 | 双对象 4 列值率对比表 + Article 报刊排版（含 Table 4/p.25 排雷） | `#1E3A8A` `#0369A1` `#E0F2FE` `#B45309` | — | [[90_蒸馏档案/cards/2022_MCM_B/paper_02_2207864_card\|22B-P2]] p.12,22,25; [[90_蒸馏档案/cards/2022_MCM_B/paper_01_2200084_card\|22B-P1]] p.23 |
| [[03_视觉与代码组件库/V_指标体系与权重_五维星形结构彩底表与同心环渐变条图\|V_指标体系与权重_五维星形结构彩底表与同心环渐变条图]] | 评价体系与权重图 | 五维 16 指标星形体系、彩底分层表与同心环+渐变条双层权重图 | `#2563EB` `#7C3AED` `#059669` `#D97706` | `hybrid_ahp_ewm_theil_and_cournot.py` | [[90_蒸馏档案/cards/2022_ICM_F/paper_03_2224021_card\|22F-P3]] p.6,9,10; [[90_蒸馏档案/cards/2022_ICM_F/paper_02_2211240_card\|22F-P2]] p.10 |
| [[03_视觉与代码组件库/V_聚类雷达与相变_层次树对比雷达基线与倒U拐点图\|V_聚类雷达与相变_层次树对比雷达基线与倒U拐点图]] | 聚类雷达与相变曲线 | 带红线截断聚类树、Before/After 雷达与倒 U 拐点竖带对比图 | `#0F766E` `#E11D48` `#2563EB` `#F59E0B` | `hybrid_ahp_ewm_theil_and_cournot.py` | [[90_蒸馏档案/cards/2022_ICM_F/paper_02_2211240_card\|22F-P2]] p.4,14,19,20; [[90_蒸馏档案/cards/2022_ICM_F/paper_03_2224021_card\|22F-P3]] p.19 |
| [[03_视觉与代码组件库/V_分解对照与矩阵瓦片_实虚基线泰尔对比与35国配额瓦片图\|V_分解对照与矩阵瓦片_实虚基线泰尔对比与35国配额瓦片图]] | 分解对比与矩阵瓦片 | 实虚线泰尔分组对比（避开 Fig.12）+ 35 国 7×5 双极性配额瓦片图 | `#1D4ED8` `#60A5FA` `#F87171` `#B91C1C` | `decomposed_equity_and_tile_matrix.py` | [[90_蒸馏档案/cards/2022_ICM_F/paper_02_2211240_card\|22F-P2]] p.21; [[90_蒸馏档案/cards/2022_ICM_F/paper_01_2208238_card\|22F-P1]] p.6,14,18,20 |
| [[03_视觉与代码组件库/V_空间势场与契约阶梯_同心辐射热力三联环与CRITIC排序图\|V_空间势场与契约阶梯_同心辐射热力三联环与CRITIC排序图]] | 空间势场与结构评价 | 三联环形比例、CRITIC 矩阵+排序条图、同心圈势场热力与四阶梯契约图 | `#0F172A` `#2563EB` `#14B8A6` `#FACC15` | `potential_field_and_cliff_tradeoff.py` | [[90_蒸馏档案/cards/2026_ICM_D/paper_01_2610917_card\|26D-P1]] p.6,12,17,19 |
| [[03_视觉与代码组件库/V_机制框图与风险对比_三引擎反馈四象限与冲击时点表\|V_机制框图与风险对比_三引擎反馈四象限与冲击时点表]] | 架构框图与风险决策表 | 三引擎闭环框图、四象限底色图、双刻度条图与冲击三时点表（含 Tab.2/Fig.6/Fig.9a 排雷） | `#15803D` `#2563EB` `#D97706` `#DC2626` | `potential_field_and_cliff_tradeoff.py` | [[90_蒸馏档案/cards/2026_ICM_D/paper_02_2615887_card\|26D-P2]] p.6,10,11,14,15,21,22 |
| [[03_视觉与代码组件库/V_时空热力与十城网格_365x24沙漏热力与四格仪表盘\|V_时空热力与十城网格_365x24沙漏热力与四格仪表盘]] | 时空热力与多城网格 | 舒适带对比条图、365×24 沙漏形热力图、十城 2×5 网格与四格仪表盘 | `#064E3B` `#10B981` `#6EE7B7` `#F59E0B` | `spatiotemporal_heatmap_and_dumbbell_sensitivity.py` | [[90_蒸馏档案/cards/2026_ICM_E/paper_01_2603456_card\|26E-P1]] p.9,10,19,22 |
| [[03_视觉与代码组件库/V_光热剖面与三态联动_约束分组柱图物理剖面与甘特双轴图\|V_光热剖面与三态联动_约束分组柱图物理剖面与甘特双轴图]] | 机理剖面与甘特联动图 | 双约束柱图、造价对比表、冬夏 3D 光热剖面与 24h 三态甘特+双轴响应图 | `#0284C7` `#0F766E` `#F59E0B` `#DC2626` | `implicit_2r2c_thermal_and_nsga_shading.py` | [[90_蒸馏档案/cards/2026_ICM_E/paper_02_2604153_card\|26E-P2]] p.12,13,15,20 |
| [[03_视觉与代码组件库/V_削峰对比与哑铃灵敏度_双至日小提琴效应量与IAPI哑铃矩阵\|V_削峰对比与哑铃灵敏度_双至日小提琴效应量与IAPI哑铃矩阵]] | 分布效应与组合敏感图 | 共色标时空削峰、双至日面积图、小提琴+`Cohen's d` 与 `IAPI` 哑铃+排序柱状组合图 | `#1E293B` `#DC2626` `#2563EB` `#F97316` | `spatiotemporal_heatmap_and_dumbbell_sensitivity.py` | [[90_蒸馏档案/cards/2026_ICM_E/paper_03_2629656_card\|26E-P3]] p.15,16,20,21 |

---

## 2. 可复用代码组件清单（独立合成数据跑通验证版）

| 脚本路径 | 分类 | 核心功能与输入输出接口 | 依赖库 | 验证状态 | 溯源双链 |
| :--- | :---: | :--- | :--- | :---: | :--- |
| `snippets/plotting/inset_zoom_recovery_timeseries.py` | `plotting` | 三阶段底色 + 冲击标注 + 左右双局部放大窗 + 恢复期箭头（输出 PNG/PDF） | `numpy`, `matplotlib` | `[x]` | [[90_蒸馏档案/collisions/2024_MCM_A_collision\|24A对撞]] |
| `snippets/plotting/equity_curve_with_inset_zooms.py` | `plotting` | 消融增益阴影区 + 3 局部放大窗 + 买卖标记徽章（输出 PNG/PDF） | `numpy`, `matplotlib` | `[x]` | [[90_蒸馏档案/collisions/2022_MCM_C_collision\|22C对撞]] |
| `snippets/solvers/three_r_stability_and_envelope.py` | `solvers` | 周期居中平滑 + Shannon 熵 + 有界 3-R 指标 + 临界崩溃双向扫描 | `numpy` | `[x]` | [[90_蒸馏档案/collisions/2024_MCM_A_collision\|24A对撞]] |
| `snippets/solvers/leak_free_backtest_and_fee_decay.py` | `solvers` | 单向填充 + 休市锁仓 + 防泄露在线回测 + Sharpe/MaxDD + 费率解析拟合 | `numpy`, `pandas` | `[x]` | [[90_蒸馏档案/collisions/2022_MCM_C_collision\|22C对撞]] |
| `snippets/plotting/nested_donut_and_step_sensitivity.py` | `plotting` | 双层嵌套区域-部门环形占比图 + 离散续航阶梯敏感性对比图 | `numpy`, `matplotlib` | `[x]` | [[90_蒸馏档案/collisions/2022_MCM_B_collision\|22B对撞]] |
| `snippets/plotting/decomposed_equity_and_tile_matrix.py` | `plotting` | 实虚线泰尔分解演化对比 + 35 国 7×5 双极性零和税补矩阵瓦片图 | `numpy`, `matplotlib` | `[x]` | [[90_蒸馏档案/collisions/2022_ICM_F_collision\|22F对撞]] |
| `snippets/solvers/coupled_reservoir_dispatch_lp_and_tradeoff.py` | `solvers` | 严格 SI 制串联水库状态冻结逐期 LP + 不可行保底柔性 Tradeoff 求解器 | `numpy`, `scipy` | `[x]` | [[90_蒸馏档案/collisions/2022_MCM_B_collision\|22B对撞]] |
| `snippets/solvers/hybrid_ahp_ewm_theil_and_cournot.py` | `solvers` | AHP($CR<0.1$) + 截面 EWM + 人口加权可分解泰尔（Pigou-Dalton 自检）+ 配额 Cournot 扩散 | `numpy`, `scipy` | `[x]` | [[90_蒸馏档案/collisions/2022_ICM_F_collision\|22F对撞]] |
| `snippets/plotting/potential_field_and_cliff_tradeoff.py` | `plotting` | 正定空间势场辐射环热力图 + 凸分段累进惩罚剪刀差对比图（输出 PNG/PDF） | `numpy`, `matplotlib` | `[x]` | [[90_蒸馏档案/collisions/2026_ICM_D_collision\|26D对撞]] |
| `snippets/plotting/spatiotemporal_heatmap_and_dumbbell_sensitivity.py` | `plotting` | 365×16 沙漏时空控制热力矩阵 + 双目标分化哑铃与 $\lvert\rho\rvert$ 排序柱状组合图 | `numpy`, `matplotlib` | `[x]` | [[90_蒸馏档案/collisions/2026_ICM_E_collision\|26E对撞]] |
| `snippets/solvers/spatial_bipartite_matching_and_cliff_gate.py` | `solvers` | 正定势场→联合概率二分图最优排期 + Softplus 泊松停工 + 累进止损/断崖门限 | `numpy`, `scipy` | `[x]` | [[90_蒸馏档案/collisions/2026_ICM_D_collision\|26D对撞]] |
| `snippets/solvers/implicit_2r2c_thermal_and_nsga_shading.py` | `solvers` | 严格能量守恒（$\sum\lambda=1$）Crank-Nicolson 隐式 2R2C 热网 + 背面钳位投影 + `Cohen's d` | `numpy` | `[x]` | [[90_蒸馏档案/collisions/2026_ICM_E_collision\|26E对撞]] |
