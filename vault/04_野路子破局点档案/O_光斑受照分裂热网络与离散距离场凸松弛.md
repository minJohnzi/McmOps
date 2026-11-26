---
type: outlier
trick_name: 光斑受照分裂热网络与离散距离场凸松弛
trigger_trap: 集总模型把辐射热均摊给整室忽略局部聚焦效应；多孔离散胞元数量无法与连续外形联动求导
sources:
  - "[[90_蒸馏档案/cards/2026_ICM_E/paper_02_2604153_card|26E-P2]]"
  - "[[90_蒸馏档案/collisions/2026_ICM_E_collision|26E对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/机理优化, stage/建模]
---

# 野路子破局点：光斑受照分裂热网络与离散距离场凸松弛

## 1. 常规思路的死胡同
- 传统 RC 热网络只设单一墙/地节点，无法体现“高热容蓄热砖究竟应铺在冬日太阳光斑落点还是阴面角落”；而 Voronoi 多孔穿孔等离散微结构因为胞元数 $n_{\text{cells}}$ 是整数且边界不可导，很难与连续三维曲面参数放入同一个连续优化循环。

## 2. 降维破局的核心巧思（已去背景化）
- **核心动作**：两项巧妙的物理与拓扑重构：
  1. **受照-阴面分裂 RC + 荷载极值红线**：按光线投射交集 $\eta_{\text{coupling}} = \frac{A_{\text{overlap}}}{A_{\text{sunspot}}}\eta_{\text{storage}}$ 将地面节点拆为直射节点 $T_s$ 与非直射节点 $T_f$，并用建筑楼板容许附加载荷给出最大厚度硬界 $t_{\max}=q_{\text{allow}}/(\rho g)$；**（实操必须补全剩余 $1-f_{\text{spot}}$ 太阳辐射至非直射区与空气，严格满足能量守恒 `sum=1.0`！）**
  2. **双预生成距离场凸插值松弛**：预先生成高低密度两张骨架边缘距离场 $E_{\text{low}}, E_{\text{high}}$，以单一连续混合权重 $\rho \in [0,1]$ 构造 $E=\rho E_{\text{high}}+(1-\rho)E_{\text{low}}$ 并叠加 Sigmoid 边界软孔径 $\sigma((w-g)/\tau)$，把不可微离散拓扑瞬间转为连续可调超参数。

## 3. 未来新题迁移触发信号
- 需结合建筑结构自重承压极限做室内局部储能布局、以及需要将离散多孔/晶格密度与宏观光滑外型耦合设计的问题。

## 4. 使用边界与论文防御性话术
- **适用边界**：双距离场线性混合本质为固定种子插值代理，高维离散组合指标（如 Canny 边缘质量分）最终仍应回代全量光线追踪进行离体离散校验。
- **防御表述**：*“Splitting the thermal mass into sunlit and shaded nodes subject to structural dead-load limits couples optical ray projection with lumped heat storage, while convex interpolation of precomputed distance fields relaxes discrete topology into a smooth optimization surrogate.”*
- **溯源双链**：[[90_蒸馏档案/cards/2026_ICM_E/paper_02_2604153_card|26E-P2]] p.9, p.15–16
