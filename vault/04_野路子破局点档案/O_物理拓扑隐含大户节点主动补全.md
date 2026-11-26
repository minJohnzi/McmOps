---
type: outlier
trick_name: 物理拓扑隐含大户节点主动补全
trigger_trap: 只按题干点名的谈判主体列平衡方程，导致同流域/同网未点名节点的取水或损耗使守恒系统性失真
sources:
  - "[[90_蒸馏档案/cards/2022_MCM_B/paper_03_2228168_card|22B-P3]]"
  - "[[90_蒸馏档案/collisions/2022_MCM_B_collision|22B对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/机理优化, stage/建模]
---

# 野路子破局点：物理拓扑隐含大户节点主动补全

## 1. 常规思路的死胡同
- 题目往往出于政策聚焦需要，只要求分析 4–5 个核心利益方的资源分配。多数队伍会机械地只给这几个主体建立物料/水量平衡方程，忽略物理干道上客观存在的中途取水方、边境下游条约刚性配额或背景损耗节点，导致系统可用总量被严重高估。

## 2. 降维破局的核心巧思（已去背景化）
- **核心动作**：采用**“物理全闭环建模 + 决策视角子集投影”**解耦策略：
  1. 在物理守恒网络（质量/能量/水量/交通流平衡）阶段，依据真实地理与工程拓扑补齐全部关键上/下游隐含节点（如将 5 州问题补全为 7 节点含邻国条约与同域隐含取水方）；
  2. 将条约下泄或不可压缩背景节点设为固定硬约束或背景流；
  3. 到利益分配评估与方案展示阶段，再将目标聚焦回题干指定的决策主体子集。

## 3. 未来新题迁移触发信号
- 当看到以下题面特征时立即联想本卡片：
  - 跨界流域调度、跨境电网互联、多层级供应链、区域碳/物流主干网络题干只重点询问部分节点时。

## 4. 使用边界与论文防御性话术
- **适用边界**：补全的隐含节点参数须来自权威公开基准或保守估算，并在表格中显式单列“背景刚性扣减（Background Treaty / Boundary Outflow）”，避免评委误以为偏离题干范围。
- **写入《假设与模型边界》的表述**：*“To preserve strict physical mass conservation along the shared corridor, non-focal boundary users and treaty obligations are explicitly incorporated into the network balance before projecting allocative metrics onto the focal stakeholders.”*
- **溯源双链**：[[90_蒸馏档案/cards/2022_MCM_B/paper_03_2228168_card|22B-P3]] p.6–7
