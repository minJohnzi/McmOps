---
type: outlier
trick_name: 不可行极值工况目标反转与底线降额
trigger_trap: 刚性约束联合冲突返回 Infeasible 时，要么盲目报“无解”收场（COMAP <=3 红线），要么擅自删核心约束
sources:
  - "[[90_蒸馏档案/cards/2022_MCM_B/paper_03_2228168_card|22B-P3]]"
  - "[[90_蒸馏档案/collisions/2022_MCM_B_collision|22B对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/机理优化, stage/建模]
---

# 野路子破局点：不可行极值工况目标反转与底线降额

## 1. 常规思路的死胡同
- 在极端枯竭或压力测试情境下，满足正常刚性需求的规划模型必然进入不可行域（`Infeasible`）。直接输出“无解”会严重触犯 COMAP 对 B 题“不可行时必须给出显式 Tradeoff”的压线规则；而手动硬减需求又往往缺少系统性优化依据。

## 2. 降维破局的核心巧思（已去背景化）
- **核心动作**：构造**“两态切换规划架构”**：
  1. **正常可解寿命测试（Feasibility-Horizon）**：先保留全部刚性需求约束，逐期滚动求解 LP 直至首次返回 `Infeasible`，将该时刻精准定义为系统的“无应急降额极限续航步数 $T^*$”；
  2. **极值反转应急态（Excess-Minimization）**：一旦越过 $T^*$ 或进入极旱/极端情景，立即触发目标反转——将刚性需求下调为最低生存底线硬约束（且须显式保底各核心部门下界，防止某部门产出被优化归零），目标函数切换为**“最小化超出最低生存底线的总资源耗散 / 加权供需缺口”**。

## 3. 未来新题迁移触发信号
- 当看到以下题面特征时立即联想本卡片：
  - 题干既问“按现行需求能支撑多久/何时崩溃”，又追问“若供给再缩水 X% 该如何应急调度”。

## 4. 使用边界与论文防御性话术
- **适用边界（⚠️ 避坑修补）**：切入反转态时，必须为每一必要产业部门保留最低比例下界（如 $\ge 10\%$ 历史基线），否则纯效益最小化会直接令高耗能部门产出归零。配套现成脚本：`snippets/solvers/coupled_reservoir_dispatch_lp_and_tradeoff.py`。
- **写入《求解与应急策略》的表述**：*“We detect the exact feasibility horizon under nominal demands via sequential LP termination, then automatically invert the objective to floor-protected excess minimization to map Pareto emergency tradeoffs inside the infeasible regime.”*
- **溯源双链**：[[90_蒸馏档案/cards/2022_MCM_B/paper_03_2228168_card|22B-P3]] p.13–14, p.19
