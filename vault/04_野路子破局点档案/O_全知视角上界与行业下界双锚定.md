---
type: outlier
trick_name: 全知视角上界与行业下界双锚定
trigger_trap: 在线（Online）序贯决策没有标准真值答案，仅与自己写的简陋 Baseline 对比说服力不足
sources:
  - "[[90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card|22C-P3]]"
  - "[[90_蒸馏档案/collisions/2022_MCM_C_collision|22C对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/数据驱动, stage/验证]
---

# 野路子破局点：全知视角上界与行业下界双锚定

## 1. 常规思路的死胡同
- 当赛题要求“证明你设计的在线策略是最优的（仅能用截至当日数据）”，常规做法只和“随机买入”或“买并持有（Buy & Hold）”对比，很难界定策略距离理论极限还有多远。

## 2. 降维破局的核心巧思（已去背景化）
- **构建“双锚定坐标系”**：
  1. **离线全知上界（God's Perspective Upper Bound）**：暂时放开因果限制，把全周期已知真实数据代入确定性优化（**切记应写成连续流量线性规划 LP 或动态规划 DP，避免含双线性项的难解 MINLP**），算出理论上任何因果策略绝对不可能超越的天花板极值；
  2. **外部行业现实基准（Real-World Benchmark）**：引入真实世界成熟机构/经典规则的同期公开绩效作为下界参考（须同步对比 Sharpe / MaxDD 等风险调整指标）。

## 3. 未来新题迁移触发信号
- 当看到以下题面或数据特征时立即联想本卡片：
  - 在线路径调度、实时能源套利、动态库存补货、未知未来到达流的资源分配（竞争比 Competitive Ratio 评估）。

## 4. 使用边界与论文防御性话术
- **适用边界**：在连续复利金融资产上，全知上界因抓住每一个日内小波动会产生天文数字（如 1000 万倍），绝对不可把“在线策略仅占全知上界的 0.001%”当作弱点直接裸报，而应搭配**对数收益比 / 单期方向捕捉率 / 风险调整后行业基准**解释在线信息不确定性溢价。
- **写入《假设与局限性》的防御表述**：*“The omniscient offline LP upper bound represents a zero-uncertainty theoretical ceiling unattainable by any causal algorithm; paired with real-world institutional benchmarks, it brackets the practical performance frontier.”*
- **溯源双链**：[[90_蒸馏档案/cards/2022_MCM_C/paper_03_2224507_card|22C-P3]] p.20–21
