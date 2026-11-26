---
type: outlier
trick_name: 预测曲线极值点数自适应视野
trigger_trap: 固定前瞻步长 H 在单边趋势期过早止盈、在高频震荡期又被远期噪声误导
sources:
  - "[[90_蒸馏档案/cards/2022_MCM_C/paper_01_2200688_card|22C-P1]]"
  - "[[90_蒸馏档案/collisions/2022_MCM_C_collision|22C对撞]]"
updated: 2026-11-25
tags: [asset/outlier, paradigm/数据驱动, stage/建模]
---

# 野路子破局点：预测曲线极值点数自适应视野

## 1. 常规思路的死胡同
- 多步滚动预测—决策系统通常写死一个固定前瞻视野 $N$（如永远看未来 5 天或 15 天）。遇到长单边走势时，未来 $N$ 天毫无拐点导致一直不敢动手或过早平仓；遇到急促波段时，固定长视野内包含 3–4 个来回波动，把拐点信号搅乱。

## 2. 降维破局的核心巧思（已去背景化）
- **核心动作**：实时统计未来 $N$ 步预测轨迹上的**局部极大/极小值总数 $E = |\text{peaks}| + |\text{troughs}|$**，据此动态伸缩视野 $N$：
  - 若 $E = 0$（预测曲线单调无拐点）→ 视野太短未看到完整波段，放大 $N \leftarrow \min(N_{\max}, \lceil 1.1N \rceil)$；
  - 若 $E \ge 2$（视野内包含多个波峰波谷）→ 纳入过多远期多周期噪声，收缩 $N \leftarrow \max(N_{\min}, \lfloor 0.9N \rfloor)$；
  - 若 $E = 1$（恰好捕获 1 个清晰主拐点）→ 按峰卖/谷买执行动作（**必须叠加双边摩擦成本覆盖门槛与严格 `<` / `>` 非平顶判定**）。

## 3. 未来新题迁移触发信号
- 当看到以下题面或数据特征时立即联想本卡片：
  - 预测输出为具备明显周期/波段形态的中期轨迹（能源峰谷调度、库存周期采购、波段切换），希望动态调整前瞻窗口长度而不引入复杂随机控制时。

## 4. 使用边界与论文防御性话术
- **适用边界（⚠️ 避坑修补）**：① 禁止在判定极值时混用 `>=` 与 `<=`（连续相等预测值会同时计入峰与谷）；② 若预测轨迹呈随机游走高频锯齿，须先平滑且必须要求拐点预期价差覆盖双边成本，否则切勿使用。
- **写入《假设与局限性》的防御表述**：*“The adaptive look-ahead horizon scales dynamically with local extrema density, expanding during monotonic regimes and contracting under high-frequency oscillations, gated by transaction-cost hurdles.”*
- **溯源双链**：[[90_蒸馏档案/cards/2022_MCM_C/paper_01_2200688_card|22C-P1]] p.11
