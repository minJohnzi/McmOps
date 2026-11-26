---
type: outlier
trick_name: 传染病学SI分室法生态迁移
trigger_trap: 单一状态变量无法分离“带伤/受损生存的贡献”与“额外致死/衰减惩罚”
sources:
  - "[[90_蒸馏档案/cards/2024_MCM_A/paper_02_2424371_card|24A-P2]]"
  - "[[90_蒸馏档案/collisions/2024_MCM_A_collision|24A对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/机理优化, stage/建模]
---

# 野路子破局点：传染病学 SI 分室法生态/磨损迁移

## 1. 常规思路的死胡同
- 在常规 Lotka-Volterra 或设备/种群存量模型中，宿主或设备往往只有一个总量变量 $H$，难以在不破坏质量/数量守恒的前提下刻画“非瞬时致死但持续削弱健康度或繁殖力”的过渡状态。

## 2. 降维破局的核心巧思（已去背景化）
- **核心动作**：跨学科移植流行病学 **SI 双室拆分法**，将单一存量拆分为健康/未受累室 $H_u$ 与受损/已感染室 $H_i$（$H=H_u+H_i$）。
- **核心约束规则**：所有新生/新投入增量统一进入健康室 $H_u$；暴露于风险因子后按质量作用率从 $H_u$ 转移至 $H_i$；受损室 $H_i$ 保留部分基础贡献但额外承受衰减惩罚率 $\alpha$（切记：扩散/迁徙项须各自按分室密度书写，不可混用总和 $H$）。
- **工程收益**：仅增加 **1 个状态变量** 与 **1 个转移速率**，即精准刻画带病生存与滞后折损效应。

## 3. 未来新题迁移触发信号
- 当看到以下题面或数据特征时立即联想本卡片：
  - 生态寄生、慢性病传播、基础设施“带病运行”老化降效、网络节点受污染但尚未宕机等非瞬时失效过程。

## 4. 使用边界与论文防御性话术
- **适用边界**：假设风险状态不可逆或无需单独建模“康复后免疫（R 室）”，且不存在垂直遗传（新生即带病）。若可自愈，应升级为 SIS 闭环。
- **写入《假设与局限性》的防御表述**：*“Following standard compartmental epidemiology, we partition the population into unimpacted ($H_u$) and impacted ($H_i$) states to separate baseline reproduction from cumulative stress mortality without introducing individual-based simulation overhead.”*
- **溯源双链**：[[90_蒸馏档案/cards/2024_MCM_A/paper_02_2424371_card|24A-P2]] p.10
