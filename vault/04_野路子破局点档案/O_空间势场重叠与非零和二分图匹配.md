---
type: outlier
trick_name: 空间势场重叠与非零和二分图匹配
trigger_trap: 面对新竞争者入局只会单向扣除市场份额（纯零和减法），忽略了双边对抗本身放大的联合流量盘子
sources:
  - "[[90_蒸馏档案/cards/2026_ICM_D/paper_01_2610917_card|26D-P1]]"
  - "[[90_蒸馏档案/collisions/2026_ICM_D_collision|26D对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/运筹决策, stage/建模]
---

# 野路子破局点：空间势场重叠与非零和二分图匹配

## 1. 常规思路的死胡同
- 当行业迎来新网点/新竞争者时，常规思路只画同心圆做市场蚕食面积扣减，得出“对手越近、自己越亏”的单向零和悲观结论，无法指导排期协同与黄金资源倾斜。

## 2. 降维破局的核心巧思（已去背景化）
- **核心动作**：用**“正定势场竞争评估 → 独立联合触达概率 → 容量受限二分图最大权匹配”**打通空间重叠与协同增量：
  1. 用严格正定体重 $w_i = e^{z_i} > 0$（修复原文 z-score 负值隐患）构造空间幂律势场 $g_i(p) = \frac{w_i}{d_i(p)^\alpha+\epsilon}$ 与份额占比 $a_i(p) = \frac{g_i(p)}{\sum_k g_k(p)}$；
  2. 计算两两对阵在市场点 $p$ 的非零和联合触达概率 $P_{p,(i,j)} = 1 - (1-a_i(p))(1-a_j(p))$ 并积分出事件联合价值 $R_{ij} = \sum_p S(p) P_{p,(i,j)}$；
  3. 以 $\eta_s R_{ij}$ 为边权求解“对阵事件 ↔ 高价值时段窗口（含容量 $C_s$）”二分图最大权匹配，证明跨区热门对阵可通过黄金窗口分配反向做大整体蛋糕。

## 3. 未来新题迁移触发信号
- 航线联合执飞、多平台内容排档、联盟赛事扩军、连锁商业选址中“既有局部客流竞争，又有协同做大总流量”的问题。

## 4. 使用边界与论文防御性话术
- **适用边界**：势场权重必须严格为正（禁直代 Z-score），且存在跨区全网吸粉时应叠加空间无关常数项。配套实测脚本：`snippets/solvers/spatial_bipartite_matching_and_cliff_gate.py`。
- **防御表述**：*“Mapping spatial attention shares $a_i(p)$ into non-zero-sum joint reach probabilities $1-(1-a_i)(1-a_j)$ and solving a capacitated bipartite assignment transforms local market overlap into global scheduling synergy.”*
- **溯源双链**：[[90_蒸馏档案/cards/2026_ICM_D/paper_01_2610917_card|26D-P1]] p.16–19
