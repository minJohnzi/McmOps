---
type: outlier
trick_name: 正交典型情景降维回归代理律
trigger_trap: 对海量全球节点/城市逐一运行耗时极长的高维启发式多目标优化（NSGA-II），导致算力崩溃与外推黑箱
sources:
  - "[[90_蒸馏档案/cards/2026_ICM_E/paper_01_2603456_card|26E-P1]]"
  - "[[90_蒸馏档案/collisions/2026_ICM_E_collision|26E对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/机理优化, stage/建模]
---

# 野路子破局点：正交典型情景降维回归代理律

## 1. 常规思路的死胡同
- 当题目要求在第一问建立高计算复杂度物理仿真+多目标优化后，于第三/四问推广到全球 10–30 个气候带/地域，逐一重跑 NSGA-II 不仅竞赛时间绝不允许，而且产出是一堆离散查表数值、缺乏通用解析规律。

## 2. 降维破局的核心巧思（已去背景化）
- **核心动作**：构造**“正交少数全量寻优 + 无量纲气候指数闭式回归代理律（Orthogonal Proxy Regression）”**：
  1. 将气候特征正交拆分为少个极端角落（如 `低纬/高纬 × 干燥/湿润` = 仅 4 个代表性典型城市）；
  2. 仅对这 4 个正交核心样本跑完完整耗时的多目标 Pareto 寻优；
  3. 以严格线性独立且无共线性的核心无量纲物理比（如 $\frac{\text{CDD}}{\text{CDD}+\text{HDD}}$，**绝不可与 $\frac{\text{HDD}}{\text{CDD}+\text{HDD}}$ 并列放入造成完全共线**）为自变量，拟合成闭式经验设计公式，从而对全球任意新城市实现毫秒级设计初值外推与清晰机理排序。

## 3. 未来新题迁移触发信号
- 新能源选址、跨全球供应链气候适配、区域电网改造等“单次精算耗时极长 + 题目要求多区域泛化规则”的赛题。

## 4. 使用边界与论文防御性话术
- **适用边界**：目标对象基础规模/体形应处于同一量级，回归特征必须经过严格非共线性检查，样本外极值城市须做残差兜底。
- **防御表述**：*“To avoid prohibitive multi-objective runtime across dozens of climate zones, full Pareto optimization is concentrated on four orthogonal corner regimes and distilled into closed-form dimensionless scaling laws for rapid global generalization.”*
- **溯源双链**：[[90_蒸馏档案/cards/2026_ICM_E/paper_01_2603456_card|26E-P1]] p.16–17
